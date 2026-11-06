def pytest_configure(config):
    config.addinivalue_line("markers", "real_folds14: reads the real folds 1-4 results.json (never fold 5)")
