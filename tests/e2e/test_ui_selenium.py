"""End-to-End browser tests using Selenium WebDriver (headless Chrome)."""

from __future__ import annotations

import socket
import threading
import time

import pytest
import uvicorn
from selenium import webdriver
from selenium.common.exceptions import StaleElementReferenceException
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from app.main import create_app


def _safe_click(wait: WebDriverWait, css_selector: str) -> None:
    def _attempt(driver):
        try:
            el = driver.find_element(By.CSS_SELECTOR, css_selector)
            if el.is_displayed() and el.is_enabled():
                el.click()
                return True
        except StaleElementReferenceException:
            return False
        return False

    wait.until(_attempt)


def _find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


@pytest.fixture
def live_server(tmp_path):
    port = _find_free_port()
    app = create_app(tmp_path / "e2e.db")
    config = uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning")
    server = uvicorn.Server(config)
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()

    deadline = time.time() + 10
    while not server.started and time.time() < deadline:
        time.sleep(0.05)

    yield f"http://127.0.0.1:{port}"
    server.should_exit = True
    thread.join(timeout=5)


@pytest.fixture
def chrome_driver():
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--window-size=1280,900")
    driver = webdriver.Chrome(options=options)
    yield driver
    driver.quit()


def test_taskflow_end_to_end_ui_workflow(live_server, chrome_driver):
    wait = WebDriverWait(chrome_driver, 10)
    chrome_driver.get(live_server)

    # 1. Verify page header and Swagger link exist
    assert "TaskFlow" in chrome_driver.title
    swagger = chrome_driver.find_element(By.ID, "swagger-link")
    assert swagger.get_attribute("href").endswith("/docs")

    # 2. Create a category
    chrome_driver.find_element(By.ID, "category-name").send_keys("Academic")
    chrome_driver.find_element(By.ID, "add-category-btn").click()
    wait.until(EC.text_to_be_present_in_element((By.ID, "category-list"), "Academic"))

    # 3. Create a task
    chrome_driver.find_element(By.ID, "task-title").send_keys("Prepare Selenium Demo")
    chrome_driver.find_element(By.ID, "task-description").send_keys("Automated UI check")
    chrome_driver.find_element(By.ID, "add-task-btn").click()
    wait.until(EC.text_to_be_present_in_element((By.ID, "task-list"), "Prepare Selenium Demo"))

    # Analytics & Notification badge update
    wait.until(EC.text_to_be_present_in_element((By.ID, "stat-total"), "1"))
    wait.until(EC.text_to_be_present_in_element((By.ID, "notif-badge"), "1"))

    # 4. Filter by keyword (verify match and no-match states)
    search_box = chrome_driver.find_element(By.ID, "filter-search")
    search_box.send_keys("NonExistentXYZ")
    wait.until(EC.visibility_of_element_located((By.ID, "empty-state")))
    search_box.clear()
    search_box.send_keys("Selenium")
    wait.until(EC.text_to_be_present_in_element((By.ID, "task-list"), "Prepare Selenium Demo"))

    # 5. Complete the task and check completion rate updates to 100%
    _safe_click(wait, ".toggle-task-btn")
    wait.until(EC.text_to_be_present_in_element((By.ID, "stat-rate"), "100%"))

    # 6. Delete the task and verify total returns to 0
    _safe_click(wait, ".delete-task-btn")
    wait.until(EC.text_to_be_present_in_element((By.ID, "stat-total"), "0"))
