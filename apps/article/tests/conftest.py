from apps.article.models import Article, Tag
from rest_framework.test import APIClient

from apps.users.models import User
import pytest


@pytest.fixture
def api_client():
    return APIClient()

@pytest.fixture
def user(db):
    return User.objects.create_user(username='test', email='test@gmail.com', password='asdfasdf1234')


@pytest.fixture
def tag(db):
    return Tag.objects.create(name='test')

@pytest.fixture
def article(db, user):
    return Article.objects.create(title='testtile', body='testtitletestcontent', author=user)



