import pytest
from rest_framework.test import APIClient
from model_bakery import baker
from students.models import Course, Student


@pytest.fixture
def client():
    """Фикстура для API-клиента"""
    return APIClient()


@pytest.fixture
def course_factory():
    """Фикстура для фабрики курсов"""
    def factory(*args, **kwargs):
        return baker.make(Course, *args, **kwargs)
    return factory


@pytest.fixture
def student_factory():
    """Фикстура для фабрики студентов"""
    def factory(*args, **kwargs):
        return baker.make(Student, *args, **kwargs)
    return factory


@pytest.mark.django_db
def test_retrieve_course(client, course_factory):
    # Arrange: Создаем курс
    course = course_factory(_quantity=1)[0]
    
    # Act: Делаем запрос на получение этого курса
    response = client.get(f'/api/v1/courses/{course.id}/')
    
    # Assert: Проверяем статус и данные
    assert response.status_code == 200
    data = response.json()
    assert data['name'] == course.name


@pytest.mark.django_db
def test_list_courses(client, course_factory):
    # Arrange: Создаем список курсов
    courses = course_factory(_quantity=10)
    
    # Act: Делаем запрос на список
    response = client.get('/api/v1/courses/')
    
    # Assert: Проверяем статус и количество
    assert response.status_code == 200
    data = response.json()
    assert len(data) == len(courses)
    for i, course in enumerate(data):
        assert course['name'] == courses[i].name


@pytest.mark.django_db
def test_filter_id_course(client, course_factory):
    # Arrange: Создаем несколько курсов
    courses = course_factory(_quantity=5)
    target_course_id = courses[2].id
    
    # Act: Фильтруем по ID
    response = client.get('/api/v1/courses/', data={'id': target_course_id})
    
    # Assert
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]['id'] == target_course_id


@pytest.mark.django_db
def test_filter_name_course(client, course_factory):
    # Arrange
    courses = course_factory(_quantity=5)
    target_course_name = courses[3].name
    
    # Act: Фильтруем по имени
    response = client.get('/api/v1/courses/', data={'name': target_course_name})
    
    # Assert
    assert response.status_code == 200
    data = response.json()
    assert any(course['name'] == target_course_name for course in data)


@pytest.mark.django_db
def test_create_course(client):
    # Arrange
    count = Course.objects.count()
    payload = {'name': 'Python Developer'}
    
    # Act
    response = client.post('/api/v1/courses/', data=payload)
    
    # Assert
    assert response.status_code == 201
    assert Course.objects.count() == count + 1
    assert Course.objects.latest('id').name == payload['name']


@pytest.mark.django_db
def test_update_course(client, course_factory):
    # Arrange
    course = course_factory()
    new_payload = {'name': 'Updated Django Course'}
    
    # Act
    response = client.patch(f'/api/v1/courses/{course.id}/', data=new_payload)
    
    # Assert
    assert response.status_code == 200
    assert Course.objects.get(id=course.id).name == new_payload['name']


@pytest.mark.django_db
def test_delete_course(client, course_factory):
    # Arrange
    course = course_factory()
    count = Course.objects.count()
    
    # Act
    response = client.delete(f'/api/v1/courses/{course.id}/')
    
    # Assert
    assert response.status_code == 204
    assert Course.objects.count() == count - 1
    
    
@pytest.mark.django_db
@pytest.mark.parametrize(
    "students_count, expected_status",
    [
        (1, 201),  # Успешно при 1 студенте
        (3, 400),  # Ошибка при 3 студентах (если лимит поставим 2)
    ]
)
def test_max_students_per_course(client, student_factory, settings, students_count, expected_status):
    # Переопределяем настройку для теста, чтобы не создавать 20 студентов
    settings.MAX_STUDENTS_PER_COURSE = 2
    
    # Arrange: Создаем студентов
    students = student_factory(_quantity=students_count)
    student_ids = [s.id for s in students]
    
    # Act
    payload = {
        'name': 'Test Course',
        'students': student_ids
    }
    response = client.post('/api/v1/courses/', data=payload)
    
    # Assert
    assert response.status_code == expected_status