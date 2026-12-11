import pytest

@pytest.fixture(autouse=True)
def use_dummy_cache(settings):
    settings.CACHES = {
        'default':{'BACKEND':'django.core.cache.backends.dummy.DummyCache' }
    }