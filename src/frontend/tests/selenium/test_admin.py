import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import ElementClickInterceptedException

'''
def login_admin(driver, base_url):
    wait = WebDriverWait(driver, 15)
    
    driver.get(f"{base_url}/login")
    wait.until(EC.presence_of_element_located((By.ID, "login-identifier"))).send_keys("admin@example.com")

    driver.find_element(By.ID,"login-password",).send_keys("Admin123!")
    driver.find_element(By.ID, "login-submit").click()
    wait.until(EC.url_contains("admin"))

'''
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

    metrics[0].click()
    

    #UC-14 x categories
    rows = wait.until(EC.presence_of_all_elements_located((By.XPATH, "//*[starts-with(@id, 'admin-category-row-')]")))
    assert len(rows) > 0

    new_cat_input = driver.find_element(By.ID, "admin-new-category-name")
    new_cat_input.send_keys(Keys.CONTROL + "a")
    new_cat_input.send_keys(Keys.DELETE)
    new_cat_input.send_keys(f"Category {int(time.time())}")
    
    driver.find_element(By.ID, "admin-new-category-submit").click()
    
    rows_after = wait.until(EC.presence_of_all_elements_located((By.XPATH, "//*[starts-with(@id, 'admin-category-row-')]")))
    assert len(rows_after) > 0


def test_citizen_cannot_access_admin_statistics(driver, base_url):
    """UC-13 autorizzazioni x Minimum guarantees"""
    wait = WebDriverWait(driver, 15)

    driver.get(f"{base_url}/login")
    
    email_input = wait.until(EC.presence_of_element_located((By.ID, "login-identifier")))
    email_input.clear()
    email_input.send_keys("citizen@example.com")

    pwd_input = driver.find_element(By.ID,"login-password",)
    pwd_input.clear()
    pwd_input.send_keys("citizen123!")

    driver.find_element(By.ID, "login-submit").click()

    driver.get(f"{base_url}/admin")
    wait.until(lambda d: "/admin" not in d.current_url)

    assert "/admin" not in driver.current_url

def test_operator_cannot_access_admin_statistics(driver, base_url):
    """UC-13 autorizzazioni x Minimum guarantees"""
    wait = WebDriverWait(driver, 15)

    driver.get(f"{base_url}/login")
    
    email_input = wait.until(EC.presence_of_element_located((By.ID, "login-identifier")))
    email_input.clear()
    email_input.send_keys("operator@example.com")

    pwd_input = driver.find_element(By.ID,"login-password",)
    pwd_input.clear()
    pwd_input.send_keys("operator123!")

    driver.find_element(By.ID, "login-submit").click()

    driver.get(f"{base_url}/admin")
    wait.until(lambda d: "/admin" not in d.current_url)

    assert "/admin" not in driver.current_url


def test_duplicate_category_name_shows_error(driver, base_url):
    """UC-14 extension 4b."""

    wait = WebDriverWait(driver, 15)
    driver.get(f"{base_url}/login")

    email_input = wait.until(EC.presence_of_element_located((By.ID, "login-identifier")))
    email_input.clear()
    email_input.send_keys("admin@example.com")

    pwd_input = driver.find_element(By.ID, "login-password")
    pwd_input.clear()
    pwd_input.send_keys("Admin123!")
    driver.find_element(By.ID, "login-submit").click()
    wait.until(EC.url_contains("admin"))

    rows = wait.until(EC.presence_of_all_elements_located((By.XPATH, "//*[starts-with(@id, 'admin-category-row-')]")))
    assert len(rows) >= 1

    row_id = rows[0].get_attribute("id").replace("admin-category-row-", "")
    existing_name_text = driver.find_element(By.ID, f"admin-category-name-{row_id}").get_attribute("value")
    assert existing_name_text, "Il nome della categoria esistente non deve essere vuoto"

    wait.until(EC.invisibility_of_element_located((By.ID, "admin-error")))
    input_field = wait.until(EC.element_to_be_clickable((By.ID, "admin-new-category-name")))
    input_field.clear()
    input_field.send_keys(existing_name_text)

    submit_btn = wait.until(EC.element_to_be_clickable((By.ID, "admin-new-category-submit")))
    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", submit_btn)
    try:
        submit_btn.click()
    except ElementClickInterceptedException:
        driver.execute_script("arguments[0].click();", submit_btn)

    error = wait.until(EC.visibility_of_element_located((By.ID, "admin-error")))
    assert error.is_displayed()


def test_admin_user_management_edit(driver, base_url):
    """UC-14 user"""

    wait = WebDriverWait(driver, 15)
    driver.get(f"{base_url}/login")
    email_input = wait.until(EC.presence_of_element_located((By.ID, "login-identifier")))
    email_input.clear()
    email_input.send_keys("admin@example.com")

    pwd_input = driver.find_element(By.ID,"login-password",)
    pwd_input.clear()
    pwd_input.send_keys("Admin123!")
    driver.find_element(By.ID, "login-submit").click()
    wait.until(EC.url_contains("admin"))

    rows = wait.until(EC.presence_of_all_elements_located((By.XPATH, "//*[starts-with(@id, 'admin-user-row-')]")))

    assert len(rows) > 0

    row_id = rows[0].get_attribute("id").replace("admin-user-row-","",)

    field = wait.until(EC.presence_of_element_located((By.ID, f"admin-user-first-name-{row_id}")))
    wait.until(EC.presence_of_element_located((By.ID, f"admin-user-last-name-{row_id}")))
    wait.until(EC.presence_of_element_located((By.ID, f"admin-user-email-{row_id}")))
    wait.until(EC.presence_of_element_located((By.ID, f"admin-user-save-{row_id}")))

    assert True

    original_value = field.get_attribute("value")
    new_value = f"Edited_{int(time.time())}"

    field.clear()
    field.send_keys(new_value)

    driver.find_element(By.ID,f"admin-user-save-{row_id}",).click()

    wait.until(lambda d: d.find_element( By.ID,f"admin-user-first-name-{row_id}",).get_attribute("value") == new_value)
    updated_value = driver.find_element(By.ID,f"admin-user-first-name-{row_id}",).get_attribute("value")

    assert updated_value == new_value

    # Restore value x repeatable
    restored_field = driver.find_element(By.ID,f"admin-user-first-name-{row_id}",)
    restored_field.clear()
    restored_field.send_keys(original_value)

    driver.find_element(By.ID,f"admin-user-save-{row_id}",).click()

    wait.until(lambda d: d.find_element(By.ID,f"admin-user-first-name-{row_id}",).get_attribute("value") == original_value)



'''
def test_admin_can_edit_user(driver, base_url):
    """UC-14 save"""

    wait = WebDriverWait(driver, 15)
    driver.get(f"{base_url}/login")
    email_input = wait.until(EC.presence_of_element_located((By.ID, "login-identifier")))
    email_input.clear()
    email_input.send_keys("admin@example.com")

    pwd_input = driver.find_element(By.ID,"login-password",)
    pwd_input.clear()
    pwd_input.send_keys("Admin123!")
    driver.find_element(By.ID, "login-submit").click()
    wait.until(EC.url_contains("admin"))

    rows = wait.until(EC.presence_of_all_elements_located((By.XPATH, "//*[starts-with(@id, 'admin-user-row-')]")))
    assert len(rows) > 0

    row_id = rows[0].get_attribute("id").replace("admin-user-row-","",)
    field = wait.until(EC.presence_of_element_located((By.ID, f"admin-user-first-name-{row_id}")))
    original_value = field.get_attribute("value")
    new_value = f"Edited_{int(time.time())}"

    field.clear()
    field.send_keys(new_value)

    driver.find_element(By.ID,f"admin-user-save-{row_id}",).click()

    wait.until(lambda d: d.find_element( By.ID,f"admin-user-first-name-{row_id}",).get_attribute("value") == new_value)
    updated_value = driver.find_element(By.ID,f"admin-user-first-name-{row_id}",).get_attribute("value")

    assert updated_value == new_value

    # Restore value x repeatable
    restored_field = driver.find_element(By.ID,f"admin-user-first-name-{row_id}",)
    restored_field.clear()
    restored_field.send_keys(original_value)

    driver.find_element(By.ID,f"admin-user-save-{row_id}",).click()

    wait.until(lambda d: d.find_element(By.ID,f"admin-user-first-name-{row_id}",).get_attribute("value") == original_value)à
    '''
