from taskloop.app.user_store import UserStore

def test_create_and_get_user():
    us = UserStore()
    user = us.create_user('tester', 'secret')
    assert us.get_user('tester') is not None
    assert user.verify_password('secret')
    assert not user.verify_password('wrong')
