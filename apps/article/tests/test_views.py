import pytest
from rest_framework.test import APIClient
@pytest.mark.django_db
def test_list_article(api_client, article, user):
    # api_client.force_authenticate(user=user)
    response = api_client.get('/articles/')
    assert response.status_code == 200
    assert len(response.data.get('results')) == 1
    assert response.data.get('results')[0]['title'] == article.title
    assert response.data.get('results')[0]['body'] == article.body

@pytest.mark.django_db
def test_list_article_not_allowed(api_client, article):
    response = api_client.get('/articles/')
    assert response.status_code == 401
