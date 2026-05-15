import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys

def test_admin_private_statistics_and_config(driver, base_url):
    """UC-13, UC-14"""
    wait = WebDriverWait(driver, 15)
    
    driver.get(f"{base_url}/login")
    email_input = wait.until(EC.presence_of_element_located((By.ID, "login-identifier")))
    email_input.send_keys(Keys.CONTROL + "a")
    email_input.send_keys(Keys.DELETE)
    email_input.send_keys("admin@example.com")
    
    pwd_input = driver.find_element(By.ID, "login-password")
    pwd_input.send_keys(Keys.CONTROL + "a")
    pwd_input.send_keys(Keys.DELETE)
    pwd_input.send_keys("Admin123!")
    
    driver.find_element(By.ID, "login-submit").click()
    wait.until(EC.url_contains("admin"))
    
    metrics = wait.until(EC.presence_of_all_elements_located((By.XPATH, "//*[starts-with(@id, 'admin-metric-item-')]")))
    assert len(metrics) > 0
    
    new_cat_input = driver.find_element(By.ID, "admin-new-category-name")
    new_cat_input.send_keys(Keys.CONTROL + "a")
    new_cat_input.send_keys(Keys.DELETE)
    new_cat_input.send_keys(f"Category {int(time.time())}")
    
    driver.find_element(By.ID, "admin-new-category-submit").click()
    
    wait.until(EC.presence_of_all_elements_located((By.XPATH, "//*[starts-with(@id, 'admin-category-row-')]")))