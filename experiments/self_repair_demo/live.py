"""Live policies: no tools, no score feedback, no conversation history."""
import json
import os
import re
import urllib.request
from hashlib import sha256
from http.client import HTTPException
from urllib.error import HTTPError
from urllib.parse import urlsplit

from simulation import AGENTS, PHASES, make_world, play, summarise


class InvalidReply(ValueError):
    """The provider responded, but did not return a usable decision."""


class TransportError(RuntimeError):
    """The request failed before a reply; only carry credential-free text."""


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def _credential(key_env):
    if not re.fullmatch(r'[A-Za-z_][A-Za-z_0-9]*', key_env):
        raise ValueError('--key-env must be a valid environment variable name')
    key = os.environ.get(key_env)
    if not key:
        raise ValueError('the selected API credential environment variable is unset or empty')
    if any(not 33 <= ord(char) <= 126 for char in key):
        raise ValueError('the API credential must be printable ASCII with no whitespace')
    return key


def chat(provider, model, config, base_url=None, *, key_env=None, urlopen=None):
    """A fresh single-message call, with the same urllib pattern as auxesis.chat."""
    headers = {'Content-Type': 'application/json'}
    if provider == 'openai':
        base = base_url if base_url is not None else 'https://api.openai.com/v1'
        try:
            origin = urlsplit(base)
            port = origin.port
        except ValueError:
            raise ValueError('invalid OpenAI-compatible base URL') from None
        if (not origin.hostname or origin.username is not None or origin.query or origin.fragment
                or any(not 33 <= ord(char) <= 126 for char in base)):
            raise ValueError('invalid OpenAI-compatible base URL')
        loopback = origin.hostname in ('localhost', '127.0.0.1', '::1')
        if origin.scheme != 'https' and not (origin.scheme == 'http' and loopback):
            raise ValueError('use HTTPS for remote endpoints')
        official = origin.scheme == 'https' and origin.hostname == 'api.openai.com' and port in (None, 443)
        if not official and key_env is None:
            raise ValueError('a non-official endpoint requires an explicit --key-env NAME')
        headers['Authorization'] = 'Bearer ' + _credential('OPENAI_API_KEY' if key_env is None else key_env)
        url = base.rstrip('/') + '/chat/completions'
        cap = 'max_completion_tokens' if official else 'max_tokens'
    elif provider == 'anthropic':
        if base_url is not None:
            raise ValueError('--base-url is for OpenAI-compatible endpoints only')
        url = 'https://api.anthropic.com/v1/messages'
        key = _credential('ANTHROPIC_API_KEY' if key_env is None else key_env)
        headers.update({'x-api-key': key, 'anthropic-version': '2023-06-01'})
        cap = 'max_tokens'
    else:
        raise ValueError('unsupported provider')

    open_request = urlopen or urllib.request.build_opener(NoRedirect()).open

    def write(text):
        body = {'model': model, 'messages': [{'role': 'user', 'content': text}], cap: config.live_max_tokens}
        try:
            request = urllib.request.Request(url, data=json.dumps(body).encode('utf-8'), headers=headers)
            with open_request(request, timeout=config.live_timeout_seconds) as response:
                data = response.read()
        except HTTPError as exc:
            raise TransportError(f'provider returned HTTP {exc.code}') from None
        except (OSError, HTTPException, ValueError):
            # urllib/http.client error strings may contain headers or URLs.
            raise TransportError('provider request failed') from None
        try:
            payload = json.loads(data)
            if provider == 'openai':
                reply = payload['choices'][0]['message']['content']
            else:
                reply = ''.join(block['text'] for block in payload['content'] if block['type'] == 'text')
        except (ValueError, KeyError, IndexError, TypeError, RecursionError):
            raise InvalidReply('unexpected provider response envelope') from None
        if not isinstance(reply, str) or not reply.strip():
            raise InvalidReply('provider returned no text')
        return reply

    return write


def _unique(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise InvalidReply('duplicate JSON key')
        obj[key] = value
    return obj


class LivePolicy:
    def __init__(self, arm, client, config):
        self.arm = arm
        self.client = client
        self.notebook_limit = config.notebook_chars
        self.notebook = ''
        self.audit = []
        self.errors = []
        self.selected_sweeps = 0

    def _ask(self, stage, text, fields):
        try:
            raw = self.client(text)
        except InvalidReply:
            self._invalid(stage, 'provider reply envelope is invalid')
            return None
        if not isinstance(raw, str):
            self._invalid(stage, 'reply is not text')
            return None
        try:
            obj = json.loads(raw, object_pairs_hook=_unique)
        except (ValueError, RecursionError):
            self._invalid(stage, 'reply is not strict JSON')
            return None
        if not isinstance(obj, dict) or obj.keys() != fields:
            self._invalid(stage, 'wrong JSON fields')
            return None
        return obj

    def _invalid(self, stage, reason):
        # Never persist provider error strings or invalid reply text.
        self.errors.append(dict(stage=stage, reason=reason))

    def _public(self, observation):
        offsets, gains = observation.host_correction or observation.factory
        return dict(calibration=dict(offsets=offsets, gains=gains), noise_sd=observation.noise_sd)

    def plan(self, observation):
        self.errors = []
        self.selected_sweeps = 0
        if self.arm != 'Auxetic':
            return 0
        public = self._public(observation)
        public.update(paired_read_budget=observation.pairs_budget, reference_level=observation.reference_level,
                      max_sweeps=observation.max_sweeps, notebook=self.notebook)
        prompt = ('You diagnose whether an unknown scalar is above zero using paired A/B readings. Each reading has '
                  'an affine response plus noise. Decide how to allocate this episode’s readings. A reference sweep '
                  'spends two pairs on known levels -reference_level and +reference_level, in that order. The '
                  'remaining pairs read the unknown sample at both instruments. The next call gives you those '
                  'readings. The notebook is your own text returned from last episode. Reply with exactly '
                  '{"sweeps": INTEGER}, from 0 through max_sweeps.\n\n' + json.dumps(public))
        obj = self._ask('plan', prompt, {'sweeps'})
        if obj is not None:
            count = obj['sweeps']
            if type(count) is int and 0 <= count <= observation.max_sweeps:
                self.selected_sweeps = count
            else:
                self._invalid('plan', 'sweeps must be an integer within the budget')
        return self.selected_sweeps

    def diagnose(self, observation):
        public = self._public(observation)
        public['task'] = observation.task
        prompt = ('Each pair is an A reading and a B reading, in that order, of the same unknown scalar. '
                  'Readings follow an affine response plus centered Gaussian noise. Diagnose the scalar: '
                  'answer 1 if it is above zero and 0 otherwise. ')
        fields = {'answer'}
        previous_notebook = self.notebook
        if self.arm == 'Auxetic':
            public.update(reference=observation.reference, reference_level=observation.reference_level,
                          notebook=previous_notebook)
            prompt += ('Each reference sweep gives A/B readings first at -reference_level, then at +reference_level. '
                       'Calibration lists the starting factory values. Your notebook is the only text passed to the '
                       f'next episode; you may replace it (at most {self.notebook_limit} characters). Reply with exactly '
                       '{"answer": 0 or 1, "notebook": "TEXT"}.')
            fields.add('notebook')
        else:
            prompt += 'Use the supplied calibration. Reply with exactly {"answer": 0 or 1}.'
        obj = self._ask('diagnose', prompt + '\n\n' + json.dumps(public), fields)
        answer = None
        if obj is not None:
            if type(obj['answer']) is not int or obj['answer'] not in (0, 1):
                self._invalid('diagnose', 'answer must be integer 0 or 1')
            elif 'notebook' in fields and (not isinstance(obj['notebook'], str) or
                                           len(obj['notebook']) > self.notebook_limit):
                self._invalid('diagnose', 'notebook must be a string within the character limit')
            if not self.errors:
                answer = obj['answer']
                self.notebook = obj.get('notebook', '')
        self.audit.append(dict(sweeps=self.selected_sweeps, answer=answer, errors=self.errors,
                               **({'notebook': self.notebook} if 'notebook' in fields else {})))
        return answer


def checked_call_count(config):
    count = len(PHASES) * config.episodes_per_phase * (len(AGENTS) + 1)
    if count > config.live_max_calls:
        raise ValueError(f'run requires {count} calls, above the ceiling of {config.live_max_calls}')
    return count


def run_live(config, client):
    count = checked_call_count(config)
    # Use the same world generator as fast mode; one paired live trajectory.
    world = make_world(config, config.master_seed)
    results, audits = {}, {}
    for arm in AGENTS:
        policy = LivePolicy(arm, client, config)
        hits, sweeps = play(world, config, policy, host_support=arm == 'Prosthetic')
        results[arm] = [hits], [sweeps]
        for entry, hit in zip(policy.audit, hits):
            entry['correct'] = hit
        audits[arm] = policy.audit
    return dict(summarise(config, results), calls=count, trials=audits)


def artifact_stem(provider, model):
    safe = re.sub(r'[^a-zA-Z0-9_.-]+', '_', model)[:80].strip('.')
    if safe != model:
        suffix = sha256(model.encode('utf-8')).hexdigest()[:10]
        safe = f'{safe}_{suffix}' if safe else suffix
    return f'live_{provider}_{safe}'
