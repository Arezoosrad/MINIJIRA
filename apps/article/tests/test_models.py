import pytest
from apps.article.models import Article, Tag, UploadJob, JobStatus


@pytest.mark.django_db
def test_tag_can_created():
    name = 'django' # Arrange
    tag = Tag.objects.create(name=name) # Act
    assert tag.name == name

@pytest.mark.django_db
def test_tag_string_representation():
    tag = Tag.objects.create(name='django')
    assert str(tag) == 'django'


@pytest.mark.django_db
def test_article_can_created(user):
    title = 'first'
    body = 'second'
    author = user
    article = Article.objects.create(title=title, body=body, author=author)
    assert article.title == title
    assert article.body == body
    assert article.author == author
    assert article.is_published == False

@pytest.mark.django_db
def test_upload_job_default_status(user):
    job = UploadJob.objects.create(upload_by=user, original_file_name='article.csv', total_rows=0, processed_rows=0, failed_rows=0)
    assert job.status == JobStatus.PENDING



@pytest.mark.django_db
def test_progress_percent(user):
    job = UploadJob.objects.create(upload_by=user, original_file_name='article.csv', total_rows=100, processed_rows=25, failed_rows=0)
    assert job.progress_percent == 25.0

@pytest.mark.django_db
def test_progress_percent_when_no_rows(user):
    job = UploadJob.objects.create(upload_by=user, original_file_name='article.csv', total_rows=0, processed_rows=0, failed_rows=0)
    assert job.progress_percent == 0







