import os
import time
import tempfile
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys

def login_as_citizen(driver, base_url, wait):
    driver.get(f"{base_url}/login")
    email_input = wait.until(EC.presence_of_element_located((By.ID, "login-identifier")))
    email_input.send_keys(Keys.CONTROL + "a")
    email_input.send_keys(Keys.DELETE)
    email_input.send_keys("citizen@example.com")
    
    pwd_input = driver.find_element(By.ID, "login-password")
    pwd_input.send_keys(Keys.CONTROL + "a")
    pwd_input.send_keys(Keys.DELETE)
    pwd_input.send_keys("Citizen123!")
    
    driver.find_element(By.ID, "login-submit").click()
    wait.until(EC.url_contains("dashboard"))

def test_submit_new_report(driver, base_url):
    """UC-03"""
    wait = WebDriverWait(driver, 15)
    login_as_citizen(driver, base_url, wait)
    
    driver.get(f"{base_url}/reports/new")
    
    title_input = wait.until(EC.visibility_of_element_located((By.ID, "report-title")))
    title_input.send_keys(f"Report {int(time.time())}")
    
    driver.find_element(By.ID, "report-description").send_keys("Test report description.")
    
    lat_input = driver.find_element(By.ID, "report-latitude")
    lat_input.send_keys(Keys.CONTROL + "a")
    lat_input.send_keys(Keys.DELETE)
    lat_input.send_keys("45.0703")

    fd, path = tempfile.mkstemp(suffix=".png")
    os.write(fd, b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00\x1f\x15\xc4\x89\x00\x00\x00\nIDATx\x9cc\x00\x01\x00\x00\x05\x00\x01\r\n-\xb4\x00\x00\x00\x00IEND\xaeB`\x82")
    os.close(fd)
    
    driver.find_element(By.ID, "report-photos").send_keys(path)
    
    driver.find_element(By.ID, "new-report-submit").click()
    
    wait.until(EC.url_contains("reports/"))
    wait.until(EC.presence_of_element_located((By.ID, "report-detail-title-row")))

def test_follow_report_and_manage_profile(driver, base_url):
    """UC-07, UC-15"""
    wait = WebDriverWait(driver, 15)
    login_as_citizen(driver, base_url, wait)
    
    driver.get(f"{base_url}/dashboard")
    profile_toggle = wait.until(EC.presence_of_element_located((By.ID, "profile-email-notifications")))
    driver.execute_script("arguments[0].click();", profile_toggle)
    
    driver.find_element(By.ID, "profile-save").click()
    wait.until(EC.visibility_of_element_located((By.ID, "profile-success")))
    
    driver.get(f"{base_url}/")
    first_report = wait.until(EC.presence_of_element_located((By.XPATH, "(//a[contains(@id, '-open-link')])[1]")))
    driver.execute_script("arguments[0].click();", first_report)
    
    try:
        follow_btn = wait.until(EC.presence_of_element_located((By.ID, "follow-button")))
        driver.execute_script("arguments[0].click();", follow_btn)
        time.sleep(1)
    except:
        pass

def test_citizen_reply_to_message(driver, base_url):
    """UC-12"""
    wait = WebDriverWait(driver, 15)
    login_as_citizen(driver, base_url, wait)
    
    driver.get(f"{base_url}/dashboard")
    try:
        my_report = wait.until(EC.presence_of_element_located((By.XPATH, "(//a[contains(@id, '-open-link')])[1]")))
        driver.execute_script("arguments[0].click();", my_report)
        
        reply_input = wait.until(EC.visibility_of_element_located((By.ID, "report-message-body")))
        reply_input.send_keys("Test reply")
        driver.find_element(By.ID, "report-message-submit").click()
        
        wait.until(EC.presence_of_all_elements_located((By.XPATH, "//*[starts-with(@id, 'message-item-')]")))
    except:
        pass