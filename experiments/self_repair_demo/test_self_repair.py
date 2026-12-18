import io
import json
import os
from contextlib import redirect_stdout
from dataclasses import FrozenInstanceError, fields, replace
from pathlib import Path
import unittest
from unittest.mock import patch

import live
import run_demo
from simulation import Config, Observation, fast_verify, make_world, play


class Withdrawal(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = fast_verify(Config())
        published = Path(__file__).parent / 'results' / 'fast_verify.json'
        cls.published = json.loads(published.read_text(encoding='utf-8'))

    def test_repeatable_and_matches_recorded_scores(self):
        tiny = replace(Config(), independent_runs=5, episodes_per_phase=9)
        self.assertEqual(json.dumps(fast_verify(tiny)), json.dumps(fast_verify(tiny)))
        for actual_report, recorded in ((self.report, self.published),
                                        (self.report['ablations'], self.published['ablations'])):
            for actual, published in zip(actual_report['phases'], recorded['phases']):
                for agent, result in actual['agents'].items():
                    self.assertEqual(result['correct'], published['agents'][agent]['correct'])
                    self.assertEqual(result['total'], published['agents'][agent]['total'])

    def test_observation_is_an_immutable_projection_and_probes_cost_reads(self):
        config = replace(Config(), episodes_per_phase=2)
        world = make_world(config, config.master_seed)
        observations = []
        testcase = self

        class Inspector:
            def check(self, observation):
                testcase.assertIs(type(observation), Observation)
                testcase.assertEqual({item.name for item in fields(observation)},
                                     {'pairs_budget', 'factory', 'noise_sd', 'reference_level',
                                      'host_correction', 'task', 'reference'})
                for hidden in ('trial', 'theta', 'answer', 'phase', 'episode', 'parameters', 'fault', '__dict__'):
                    with testcase.assertRaises(AttributeError):
                        getattr(observation, hidden)
                with testcase.assertRaises(FrozenInstanceError):
                    observation.host_correction = ((7, 7), (8, 8))

            def plan(self, observation):
                self.check(observation)
                testcase.assertEqual(observation.task, ())
                testcase.assertEqual(observation.reference, ())
                return 1

            def diagnose(self, observation):
                self.check(observation)
                testcase.assertEqual(len(observation.task), config.read_pairs - 2)
                testcase.assertEqual(len(observation.reference), 1)
                testcase.assertIsInstance(observation.task[0], tuple)
                observations.append(observation)
                return True  # A bool must not be scored as the integer 1.

        hits, _ = play(world, config, Inspector())
        self.assertTrue(any(trial.answer == 1 for trial in world))
        self.assertFalse(any(hits))
        play(world, config, Inspector(), host_support=True)
        unsupported = observations[:len(world)]
        supported = observations[len(world):]
        self.assertTrue(all(o.host_correction is None for o in unsupported))
        self.assertEqual([o.host_correction for o in supported],
                         [trial.host_correction for trial in world[:4]] + [world[3].host_correction] * 2)
        self.assertEqual([o.task for o in unsupported], [o.task for o in supported])
        self.assertEqual([o.reference for o in unsupported], [o.reference for o in supported])

    def test_closed_form_in_independent_run_interval(self):
        check = self.report['closed_form_check']
        lo, hi = self.report['phases'][0]['agents']['Frozen']['confidence_interval']
        self.assertLess(lo, check['expected'])
        self.assertLess(check['expected'], hi)
        self.assertLess(check['absolute_error'], .003)  # Recorded error: 0.002414.

    def test_drift_withdrawal_and_recovery(self):
        first, drift, withdrawn = (p['agents'] for p in self.report['phases'])
        # Round margins inward from the recorded phase changes, not to exact sample rates.
        self.assertGreater(first['Frozen']['accuracy'] - drift['Frozen']['accuracy'], .28)
        self.assertLess(abs(first['Prosthetic']['accuracy'] - drift['Prosthetic']['accuracy']), .01)
        self.assertLess(abs(first['Auxetic']['accuracy'] - drift['Auxetic']['accuracy']), .02)
        self.assertGreater(first['Prosthetic']['accuracy'] - first['Auxetic']['accuracy'], .04)
        self.assertGreater(drift['Prosthetic']['accuracy'] - withdrawn['Prosthetic']['accuracy'], .35)
        self.assertGreater(withdrawn['Auxetic']['accuracy'] - withdrawn['Prosthetic']['accuracy'], .30)
        self.assertLess(abs(first['Auxetic']['accuracy'] - withdrawn['Auxetic']['accuracy']), .02)
        curve = self.report['rolling_accuracy']['Auxetic']
        onset = self.report['phases'][2]['start_episode'] - 1
        self.assertGreater(curve[-1] - curve[onset], .09)
        self.assertGreater(withdrawn['Auxetic']['mean_reference_reads'], first['Auxetic']['mean_reference_reads'])


class Live(unittest.TestCase):
    def test_provider_requests_via_in_process_client(self):
        seen = []
        replies = iter((b'{"choices":[{"message":{"content":"{\\"answer\\":1}"}}]}',
                        b'{"content":[{"type":"thinking","thinking":"private"},'
                        b'{"type":"text","text":"{\\"answer\\":0}"}]}'))

        def fake_open(request, *, timeout):
            seen.append((request.full_url, dict(request.header_items()), json.loads(request.data), timeout))
            return io.BytesIO(next(replies))

        config = Config()
        with patch.dict('os.environ', {'OPENAI_API_KEY': 'test-openai', 'ANTHROPIC_API_KEY': 'test-anthropic',
                                       'ALT_TEST_KEY': 'test-alt'}):
            with self.assertRaisesRegex(ValueError, 'explicit --key-env'):
                live.chat('openai', 'test', config, 'https://api.openai.com:444/v1', urlopen=fake_open)
            client = live.chat('openai', 'test', config, 'https://example.test/v1',
                               key_env='ALT_TEST_KEY', urlopen=fake_open)
            self.assertEqual(client('A'), '{"answer":1}')
            self.assertEqual(live.chat('anthropic', 'test', config, urlopen=fake_open)('B'), '{"answer":0}')
        self.assertEqual(seen, [
            ('https://example.test/v1/chat/completions', {'Content-type': 'application/json',
                                                         'Authorization': 'Bearer test-alt'},
             {'model': 'test', 'messages': [{'role': 'user', 'content': 'A'}], 'max_tokens': 512}, 25),
            ('https://api.anthropic.com/v1/messages', {'Content-type': 'application/json',
                                                     'X-api-key': 'test-anthropic', 'Anthropic-version': '2023-06-01'},
             {'model': 'test', 'messages': [{'role': 'user', 'content': 'B'}], 'max_tokens': 512}, 25),
        ])

    def test_credentials_do_not_leak_through_validation_or_transport_errors(self):
        credential = 'test-secret-never-log'
        config = replace(Config(), independent_runs=1, episodes_per_phase=1)

        def fake_open(request, *, timeout):
            self.assertEqual(request.get_header('Authorization'), f'Bearer {credential}')
            raise ValueError(f'invalid header value: {request.get_header("Authorization")}')

        with patch.dict('os.environ', {'OPENAI_API_KEY': credential + '\n'}):
            with self.assertRaisesRegex(ValueError, 'printable ASCII with no whitespace') as rejected:
                live.chat('openai', 'test', config, urlopen=fake_open)
            self.assertNotIn(credential, str(rejected.exception))
        with patch.dict('os.environ', {'OPENAI_API_KEY': credential}):
            client = live.chat('openai', 'test', config, urlopen=fake_open)
            with self.assertRaisesRegex(live.TransportError, '^provider request failed$') as aborted:
                live.run_live(config, client)
            self.assertNotIn(credential, str(aborted.exception))

    def test_run_live_refuses_over_budget_before_any_call(self):
        def forbidden(_):
            self.fail('made a provider call above the ceiling')

        with self.assertRaisesRegex(ValueError, 'requires 864 calls, above the ceiling of 72'):
            live.run_live(Config(), forbidden)

    def test_live_cache_notebook_budget_and_invalid_replies(self):
        seen = []
        aux_plans = aux_diagnoses = 0

        def fake_chat(prompt):
            nonlocal aux_plans, aux_diagnoses
            public = json.loads(prompt.rsplit('\n\n', 1)[1])
            seen.append(public)
            if 'max_sweeps' in public:
                aux_plans += 1
                return '{"sweeps":true}' if aux_plans == 1 else '{"sweeps":1}'
            if 'notebook' in public:
                aux_diagnoses += 1
                if aux_diagnoses == 3:
                    return '{"answer":0,"answer":1,"notebook":"do not keep"}'
                return json.dumps(dict(answer=1, notebook=f'note {aux_diagnoses}'))
            return '{"answer":1}'

        config = replace(Config(), independent_runs=1, episodes_per_phase=2)
        result = live.run_live(config, fake_chat)
        self.assertEqual(result['calls'], 24)
        self.assertEqual(len(seen), 24)
        frozen, prosthetic, auxetic = seen[:6], seen[6:12], seen[12:]
        self.assertEqual(frozen[:2], prosthetic[:2])
        self.assertEqual([o['task'] for o in frozen], [o['task'] for o in prosthetic])
        self.assertEqual(set(prosthetic[3]), {'calibration', 'noise_sd', 'task'})
        self.assertNotEqual(prosthetic[2]['calibration'], prosthetic[3]['calibration'])
        self.assertEqual(prosthetic[4]['calibration'], prosthetic[3]['calibration'])
        self.assertEqual(prosthetic[5]['calibration'], prosthetic[3]['calibration'])
        self.assertEqual(auxetic[0]['notebook'], '')
        self.assertEqual(auxetic[2]['notebook'], '')  # Invalid plan: no notebook write.
        self.assertEqual(auxetic[4]['notebook'], 'note 2')
        self.assertEqual(auxetic[6]['notebook'], 'note 2')  # Duplicate-key answer rejected.
        self.assertEqual(len(auxetic[3]['task']), config.read_pairs - 2)
        self.assertEqual(len(auxetic[3]['reference']), 1)
        rows = result['trials']['Auxetic']
        for entry, stage in ((rows[0], 'plan'), (rows[2], 'diagnose')):
            self.assertIsNone(entry['answer'])
            self.assertFalse(entry['correct'])
            self.assertEqual(entry['errors'][0]['stage'], stage)
        self.assertEqual(rows[2]['notebook'], 'note 2')

    def test_dry_run_no_provider_or_artifacts(self):
        stdout = io.StringIO()
        with patch.object(run_demo, 'chat') as chat, patch.object(run_demo, '_save') as save, redirect_stdout(stdout):
            run_demo.main(['--live', '--model', 'fake', '--episodes-per-phase', '2', '--max-calls', '24', '--dry-run'])
        chat.assert_not_called()
        save.assert_not_called()
        self.assertEqual(stdout.getvalue(), '24 provider calls (2 episodes per phase; ceiling 24).\n')


if __name__ == '__main__':
    unittest.main()
