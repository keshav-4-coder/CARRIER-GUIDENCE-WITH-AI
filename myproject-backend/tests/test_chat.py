from types import SimpleNamespace
from unittest.mock import patch

from django.test import override_settings
from google.genai import errors

from chat import mentor
from chat.models import Message, Roadmap

from .base import Case

ROADMAP = {
    'career': 'Data analyst', 'summary': 's', 'timeline': '1 year', 'skills': ['SQL'],
    'steps': [{'title': 'Learn SQL', 'duration': '1 month', 'details': 'd'},
              {'title': 'Build a project', 'duration': '2 months', 'details': 'd'}],
    'jobs': ['Analyst'], 'resources': [{'name': 'Kaggle', 'what': 'practice'}],
}


def reply(text='Hello', roadmap=None):
    return mentor.Reply(message=text, roadmap=roadmap)


class ChatTests(Case):
    def setUp(self):
        super().setUp()
        self.sign_in(self.student)

    def send(self, text='Hi', answer=None):
        with patch('chat.views.mentor.ask', return_value=answer or reply()) as ask:
            return self.client.post('/api/chat/', {'message': text}), ask

    def test_needs_an_account(self):
        self.client.force_authenticate(None)
        self.assertEqual(self.client.get('/api/chat/').status_code, 401)

    def test_conversation_is_remembered_and_private(self):
        self.send('I like maths', reply('What else?'))
        _, ask = self.send('And computers')
        self.assertEqual([m['content'] for m in ask.call_args[0][0]], ['I like maths', 'What else?', 'And computers'])
        self.sign_in(self.other)
        self.assertEqual(self.client.get('/api/chat/').data, [])

    def test_roadmap_is_saved_once_per_career(self):
        self.send(answer=reply(roadmap=ROADMAP))
        self.send(answer=reply(roadmap=ROADMAP))
        self.assertEqual(Roadmap.objects.filter(user=self.student).count(), 1)

    def test_failed_answer_saves_nothing(self):
        with patch('chat.views.mentor.ask', side_effect=mentor.MentorError('Busy', 503)):
            answer = self.client.post('/api/chat/', {'message': 'Hi'})
        self.assertEqual((answer.status_code, answer.data['detail']), (503, 'Busy'))
        self.assertEqual(Message.objects.count(), 0)

    def test_empty_and_huge_messages_are_refused(self):
        self.assertEqual(self.client.post('/api/chat/', {'message': '  '}).status_code, 400)
        self.assertEqual(self.client.post('/api/chat/', {'message': 'x' * 2001}).status_code, 400)

    def test_ticking_steps(self):
        self.send(answer=reply(roadmap=ROADMAP))
        url = f'/api/chat/roadmaps/{Roadmap.objects.get().pk}/'
        self.assertEqual(self.client.patch(url, {'done_steps': [1, 0, 1]}, format='json').data['done_steps'], [0, 1])
        self.assertEqual(self.client.patch(url, {'done_steps': [9]}, format='json').status_code, 400)
        self.sign_in(self.other)
        self.assertEqual(self.client.patch(url, {'done_steps': []}, format='json').status_code, 404)

    def test_rate_limit(self):
        codes = [self.send()[0].status_code for _ in range(16)]
        self.assertEqual((codes[14], codes[15]), (201, 429))


@override_settings(GEMINI_API_KEY='')
class MentorTests(Case):
    def test_without_a_key_it_says_so(self):
        with override_settings(ANTHROPIC_API_KEY='', GEMINI_API_KEY=''), self.assertRaises(mentor.MentorError) as caught:
            mentor.ask([{'role': 'user', 'content': 'Hi'}])
        self.assertEqual(caught.exception.status, 503)

    @override_settings(ANTHROPIC_API_KEY='test')
    @patch('anthropic.Anthropic')
    def test_long_history_is_trimmed_to_start_with_the_student(self, client):
        client().messages.parse.return_value = SimpleNamespace(stop_reason='end_turn', parsed_output=reply())
        history = [{'role': 'user' if i % 2 == 0 else 'assistant', 'content': str(i)} for i in range(31)]
        mentor.ask(history)
        sent = client().messages.parse.call_args.kwargs['messages']
        self.assertEqual((sent[0]['role'], sent[-1]['content']), ('user', '30'))
        self.assertLessEqual(len(sent), mentor.HISTORY_LIMIT)

    @override_settings(ANTHROPIC_API_KEY='test')
    @patch('anthropic.Anthropic')
    def test_refusals_and_cut_off_answers_are_explained(self, client):
        for reason, status in (('refusal', 422), ('max_tokens', 502)):
            client().messages.parse.return_value = SimpleNamespace(stop_reason=reason, parsed_output=None)
            with self.assertRaises(mentor.MentorError) as caught:
                mentor.ask([{'role': 'user', 'content': 'Hi'}])
            self.assertEqual(caught.exception.status, status)


@override_settings(GEMINI_API_KEY='test', ANTHROPIC_API_KEY='test', GEMINI_MODELS=['first', 'second'])
@patch('google.genai.Client')
class GeminiTests(Case):
    HI = [{'role': 'assistant', 'content': 'old'}, {'role': 'user', 'content': 'Hi'}, {'role': 'assistant', 'content': 'Hello'},
          {'role': 'user', 'content': 'I like maths'}]

    def test_is_used_first_and_gets_the_conversation(self, client):
        generate = client().models.generate_content
        generate.return_value.text = reply('What else?', ROADMAP).model_dump_json()
        with patch('anthropic.Anthropic') as claude:
            answer = mentor.ask(self.HI, 'Sita')
        claude.assert_not_called()
        self.assertEqual((answer.message, answer.roadmap.career), ('What else?', 'Data analyst'))
        sent = generate.call_args.kwargs
        self.assertEqual([c.role for c in sent['contents']], ['user', 'model', 'user'])
        self.assertIn('Sita', sent['config'].system_instruction)

    def test_uses_the_next_model_when_one_runs_out(self, client):
        good = SimpleNamespace(text=reply('Hi').model_dump_json())
        generate = client().models.generate_content
        for problem in (errors.ServerError(503, {}), errors.ClientError(429, {})):
            generate.reset_mock()
            generate.side_effect = [problem, good]
            self.assertEqual(mentor.ask(self.HI).message, 'Hi')
        self.assertEqual([c.kwargs['model'] for c in generate.call_args_list], ['first', 'second'])
        generate.side_effect = errors.ClientError(429, {})
        self.assertEqual(self.status(), 503)

    def test_problems_are_explained(self, client):
        generate = client().models.generate_content
        for problem, status in ((errors.ClientError(400, {}), 503), (errors.ServerError(500, {}), 503)):
            generate.side_effect = problem
            self.assertEqual(self.status(), status)
        generate.side_effect = None
        for blocked, status in (('SAFETY', 422), (None, 502)):
            generate.return_value = SimpleNamespace(text=None, prompt_feedback=SimpleNamespace(block_reason=blocked))
            self.assertEqual(self.status(), status)

    def status(self):
        with self.assertRaises(mentor.MentorError) as caught:
            mentor.ask(self.HI)
        return caught.exception.status
