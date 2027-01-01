import os, tempfile, unittest
from unittest.mock import patch, Mock
from pathlib import Path
import publish as p

class Test(unittest.TestCase):
    def setUp(self):
        folder=tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.addCleanup(os.chdir,os.getcwd())
        os.chdir(folder.name)
        Path('review.txt').write_text(p.stories['moon'][0]+'\nsource\n',encoding='utf8')
        p.VIDEO.write_bytes(b'example')
        self.enterContext(patch.dict(os.environ,{'GH_TOKEN':'test','GITHUB_SHA':'dummy','BUFFER_API_KEY':'sample','YOUTUBE_OAUTH_JSON':'test'},clear=True))
        self.api=self.enterContext(patch.object(p,'api'))
        self.enterContext(patch.object(p.requests,'post',side_effect=AssertionError))
        self.enterContext(patch.object(p.requests,'put',side_effect=AssertionError))

    def test_recovery(self):
        os.environ.update(GITHUB_REPOSITORY='RevanAI00/reaven-studio',
                          GITHUB_REF='refs/heads/main', GITHUB_EVENT_NAME='workflow_dispatch')
        with patch.object(p,'claim',side_effect=[True,False]) as reserve, patch.object(p,'publish') as send:
            for mode in ('demo','batch'):
                os.environ['REAVEN_MODE']=mode
                with self.assertRaises(SystemExit):
                    p.deliver('moon')
            os.environ['REAVEN_MODE']='recover-today'
            p.deliver('moon')
            os.environ['GITHUB_EVENT_NAME']='schedule'
            p.deliver('moon')
            self.assertEqual(reserve.call_args_list[0],reserve.call_args_list[1])
            send.assert_called_once_with('moon')

    def test_current_marker(self):
        os.environ.update(GITHUB_ACTIONS='true',GITHUB_REF='refs/heads/main')
        self.api.side_effect=[Mock(status_code=200,json=lambda: {'object':{'sha':'latest'}}),Mock(status_code=201)]
        self.assertTrue(p.claim('youtube','a'))
        self.assertEqual(self.api.call_args.kwargs['json']['sha'],'latest')

    def test_duplicate(self):
        self.api.side_effect=[Mock(status_code=x) for x in (201,422,200,403)]
        self.assertTrue(p.claim('youtube','a'))
        self.assertFalse(p.claim('youtube','a'))
        with self.assertRaises(RuntimeError):
            p.claim('youtube','b')

    def test_excluded(self):
        Path('review.txt').write_text(p.extras['parable'][0]+'\n\n',encoding='utf8')
        p.publish('parable')
        self.api.assert_not_called()

    def test_missing(self):
        os.environ.clear()
        with self.assertRaises(SystemExit):
            p.publish('moon')
        self.api.assert_not_called()

    def test_wrong_handle(self):
        with patch.object(p,'gql',side_effect=[{'account':{'organizations':[{'id':'o'}]}},{'channels':[{'service':'tiktok','name':'other'}]}]):
            with self.assertRaises(ValueError): p.channel('tiktok')

    def test_social(self):
        with patch.object(p,'gql',return_value={'createPost':{'post':{'id':'a'}}}) as gql:
            for service in ['instagram','tiktok']:
                self.assertEqual(p.buffer(service,'c','a','hi'),'a')
                body=gql.call_args.kwargs['input']
                self.assertEqual(body['mode'],'shareNow')
                self.assertTrue(body['metadata'][service]['isAiGenerated'])

    def test_timeout(self):
        with patch.object(p,'youtube_token',return_value='dummy'),patch.object(p,'youtube',side_effect=TimeoutError) as yt,patch.object(p,'claim',side_effect=[True,False,False,False,False,False]),patch.object(p,'channel',return_value=('org','id')),patch.object(p,'upload',return_value='media'):
            with self.assertRaises(SystemExit): p.publish('moon')
            p.publish('moon')
            yt.assert_called_once()

    def test_wrong_youtube(self):
        os.environ['YOUTUBE_OAUTH_JSON']='{"client_id":"id","client_secret":"x","refresh_token":"y"}'
        self.api.return_value=Mock(status_code=200,json=lambda:{'items':[{'id':'wrong'}]})
        with patch.object(p.requests,'post',return_value=Mock(status_code=200,json=lambda:{'access_token':'dummy'})):
            with self.assertRaises(ValueError): p.youtube_token()

if __name__=='__main__':
    unittest.main()
