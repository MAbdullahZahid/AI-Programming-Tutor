import unittest
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

class TutorTests(unittest.TestCase):
    def setUp(self):
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service)
        self.driver.get("http://localhost:3000")  # or http://localhost:30080 if testing k8s

    def test_homepage_loads(self):
        self.assertIn("Tutor", self.driver.title)

    def test_chat_form_behavior(self):
        # change these IDs to match your real React element ids
        input_box = self.driver.find_element(By.ID, "chat-input")
        input_box.send_keys("What is a for loop?")
        self.driver.find_element(By.ID, "send-btn").click()
        time.sleep(2)
        response = self.driver.find_element(By.CLASS_NAME, "bot-response")
        self.assertTrue(response.is_displayed())

    def test_navigation(self):
        nav_link = self.driver.find_element(By.LINK_TEXT, "Dashboard")
        nav_link.click()
        time.sleep(1)
        self.assertIn("dashboard", self.driver.current_url.lower())

    def tearDown(self):
        self.driver.quit()

if __name__ == "__main__":
    unittest.main()