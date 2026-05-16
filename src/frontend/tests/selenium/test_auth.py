import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys

def test_login_and_logout_citizen_success(driver, base_url):
    """UC-02, UC-16"""
    driver.get(f"{base_url}/login")
    wait = WebDriverWait(driver, 15)
    
    username_input = wait.until(EC.presence_of_element_located((By.ID, "login-identifier")))
    username_input.send_keys(Keys.CONTROL + "a")
    username_input.send_keys(Keys.DELETE)
    username_input.send_keys("citizen@example.com")
    
    password_input = driver.find_element(By.ID, "login-password")
    password_input.send_keys(Keys.CONTROL + "a")
    password_input.send_keys(Keys.DELETE)
    password_input.send_keys("Citizen123!")
    
    driver.find_element(By.ID, "login-submit").click()
    wait.until(EC.url_contains("dashboard"))
    
    logout_button = wait.until(EC.element_to_be_clickable((By.ID, "logout-button")))
    logout_button.click()
    wait.until(lambda d: "login" in d.current_url or d.current_url.rstrip("/") == base_url.rstrip("/"))

def test_login_invalid_credentials_extension(driver, base_url):
    """UC-02 Ext 4a Ext 4b"""
    driver.get(f"{base_url}/login")
    wait = WebDriverWait(driver, 15)
    
    email_input = wait.until(EC.presence_of_element_located((By.ID, "login-identifier")))
    email_input.send_keys(Keys.CONTROL + "a")
    email_input.send_keys(Keys.DELETE)
    email_input.send_keys("wrong@example.com")
    
    password_input = driver.find_element(By.ID, "login-password")
    password_input.send_keys(Keys.CONTROL + "a")
    password_input.send_keys(Keys.DELETE)
    password_input.send_keys("WrongPass123!")
    
    driver.find_element(By.ID, "login-submit").click()
    error_message = wait.until(EC.visibility_of_element_located((By.ID, "login-error")))
    assert error_message.is_displayed()

def test_register_account_missing_fields(driver, base_url):
    """UC-01 Ext 4c"""
    driver.get(f"{base_url}/register")
    wait = WebDriverWait(driver, 15)
    
    first_name = wait.until(EC.presence_of_element_located((By.ID, "register-first-name")))
    first_name.send_keys("Mario")
    
    driver.find_element(By.ID, "register-submit").click()
    
    username_input = driver.find_element(By.ID, "register-username")
    is_valid = driver.execute_script("return arguments[0].checkValidity();", username_input)
    assert is_valid is False

def test_register_account_success_and_duplicates(driver, base_url):
    """UC-01 Main, Ext 4a, Ext 4b"""
    driver.get(f"{base_url}/register")
    wait = WebDriverWait(driver, 15)
    
    unique_username = f"mariorossi_{int(time.time())}"
    unique_email = f"newuser_{int(time.time())}@example.com"
    
    wait.until(EC.presence_of_element_located((By.ID, "register-first-name"))).send_keys("Mario")
    driver.find_element(By.ID, "register-last-name").send_keys("Rossi")
    driver.find_element(By.ID, "register-username").send_keys(unique_username)
    driver.find_element(By.ID, "register-email").send_keys(unique_email)
    driver.find_element(By.ID, "register-password").send_keys("SecurePass123!")
    
    driver.find_element(By.ID, "register-submit").click()
    
    wait.until(EC.visibility_of_element_located((By.ID, "register-success")))
    wait.until(EC.presence_of_element_located((By.ID, "verification-link")))
    
    driver.refresh()
    
    first_name = wait.until(EC.presence_of_element_located((By.ID, "register-first-name")))
    first_name.send_keys("Mario")
    driver.find_element(By.ID, "register-last-name").send_keys("Rossi")
    driver.find_element(By.ID, "register-username").send_keys(unique_username)
    driver.find_element(By.ID, "register-email").send_keys(unique_email)
    driver.find_element(By.ID, "register-password").send_keys("SecurePass123!")
    
    driver.find_element(By.ID, "register-submit").click()
    
    error_message = wait.until(EC.visibility_of_element_located((By.ID, "register-error")))
    assert error_message.is_displayed()