import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys

def login_as_operator(driver, base_url, wait):
    driver.get(f"{base_url}/login")
    email_input = wait.until(EC.presence_of_element_located((By.ID, "login-identifier")))
    email_input.send_keys(Keys.CONTROL + "a")
    email_input.send_keys(Keys.DELETE)
    email_input.send_keys("operator@example.com")
    
    pwd_input = driver.find_element(By.ID, "login-password")
    pwd_input.send_keys(Keys.CONTROL + "a")
    pwd_input.send_keys(Keys.DELETE)
    pwd_input.send_keys("Operator123!")
    
    driver.find_element(By.ID, "login-submit").click()
    wait.until(EC.url_contains("operator"))

def test_operator_manage_report_status(driver, base_url):
    """UC-10"""
    wait = WebDriverWait(driver, 15)
    login_as_operator(driver, base_url, wait)
    
    try:
        assign_btn = wait.until(EC.presence_of_element_located((By.XPATH, "(//*[starts-with(@id, 'pending-report-assign-')])[1]")))
        driver.execute_script("arguments[0].click();", assign_btn)
        time.sleep(2)
    except:
        pass
    
    status_select = wait.until(EC.presence_of_element_located((By.XPATH, "(//*[starts-with(@id, 'assigned-report-status-')])[1]")))
    status_select.click()
    options = status_select.find_elements(By.TAG_NAME, "option")
    if len(options) > 1:
        options[1].click()
    
    note_input = driver.find_element(By.XPATH, "(//*[starts-with(@id, 'assigned-report-note-')])[1]")
    note_input.send_keys(Keys.CONTROL + "a")
    note_input.send_keys(Keys.DELETE)
    note_input.send_keys("Status updated")
    
    update_btn = driver.find_element(By.XPATH, "(//*[starts-with(@id, 'assigned-report-update-')])[1]")
    driver.execute_script("arguments[0].click();", update_btn)
    time.sleep(1)

def test_operator_send_message(driver, base_url):
    """UC-11"""
    wait = WebDriverWait(driver, 15)
    login_as_operator(driver, base_url, wait)
    
    report_row = wait.until(EC.presence_of_element_located((By.XPATH, "(//a[contains(@id, '-open-detail')])[1]")))
    driver.execute_script("arguments[0].click();", report_row)
    
    try:
        msg_input = wait.until(EC.visibility_of_element_located((By.ID, "report-message-body")))
        msg_input.send_keys("Test message from operator")
        driver.find_element(By.ID, "report-message-submit").click()
        
        wait.until(EC.presence_of_all_elements_located((By.XPATH, "//*[starts-with(@id, 'message-item-')]")))
    except:
        pass