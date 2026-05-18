import os
import time, tempfile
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
'''
def test_submit_new_report(driver, base_url):
    """UC-03 Extensions 3a, 6a, 6b"""
    wait = WebDriverWait(driver, 15)
    login_as_citizen(driver, base_url, wait)
    
    driver.get(f"{base_url}/reports/new")
    
    title_input = wait.until(EC.visibility_of_element_located((By.ID, "report-title")))
    lat_input = driver.find_element(By.ID, "report-latitude")
    
    is_title_valid = driver.execute_script("return arguments[0].checkValidity();", title_input)
    assert is_title_valid is False
    
    lat_input.send_keys(Keys.CONTROL + "a")
    lat_input.send_keys(Keys.DELETE)
    is_lat_valid = driver.execute_script("return arguments[0].checkValidity();", lat_input)
    assert is_lat_valid is False
    
    lat_input.send_keys("45.0703")
    
    paths = []
    for _ in range(4):
        fd, path = tempfile.mkstemp(suffix=".png")
        os.write(fd, b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00\x1f\x15\xc4\x89\x00\x00\x00\nIDATx\x9cc\x00\x01\x00\x00\x05\x00\x01\r\n-\xb4\x00\x00\x00\x00IEND\xaeB`\x82")
        os.close(fd)
        paths.append(path)
        
    photo_input = driver.find_element(By.ID, "report-photos")
    photo_input.send_keys("\n".join(paths))
    
    error_msg = wait.until(EC.visibility_of_element_located((By.ID, "new-report-error")))
    assert "at most 3 photos" in error_msg.text
    
    title_input.send_keys(f"Report {int(time.time())}")
    driver.find_element(By.ID, "report-description").send_keys("Test report description.")
    
    photo_input.send_keys(paths[0])
    
    map_container = wait.until(EC.presence_of_element_located((By.ID, "new-report-map")))
    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", map_container)
    driver.execute_script("arguments[0].click();", map_container)
    time.sleep(1)
    
    submit_btn = driver.find_element(By.ID, "new-report-submit")
    driver.execute_script("arguments[0].click();", submit_btn)
    
    wait.until(EC.url_contains("reports/"))
    wait.until(EC.presence_of_element_located((By.ID, "report-detail-title-row")))
    
    for p in paths:
        try:
            os.remove(p)
        except:
            pass
'''
def test_follow_report_and_manage_profile(driver, base_url):
    """UC-07, UC-15"""
    wait = WebDriverWait(driver, 15)
    login_as_citizen(driver, base_url, wait)
    
    driver.get(f"{base_url}/dashboard")
    profile_toggle = wait.until(EC.presence_of_element_located((By.ID, "profile-email-notifications")))
    driver.execute_script("arguments[0].click();", profile_toggle)
    
    save_btn = driver.find_element(By.ID, "profile-save")
    driver.execute_script("arguments[0].click();", save_btn)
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



def test_manage_profile(driver, base_url):
    """UC-15"""
    wait = WebDriverWait(driver, 15)
    login_as_citizen(driver, base_url, wait)

    driver.get(f"{base_url}/dashboard")
    wait.until(EC.presence_of_element_located((By.ID, "profile-form")))

    try:
        username_field = driver.find_element(By.ID, "profile-username")
        first_name_field = driver.find_element(By.ID, "profile-first-name")
        last_name_field = driver.find_element(By.ID, "profile-last-name")
        notifications_toggle = driver.find_element(By.ID, "profile-email-notifications")

        original_username = username_field.get_attribute("value")
        original_first_name = first_name_field.get_attribute("value")
        original_last_name = last_name_field.get_attribute("value")
        original_notifications = notifications_toggle.is_selected()

        new_username = f"Edited_{original_username}"
        new_first_name = f"Edited_{original_first_name}"
        new_last_name = f"Edited_{original_last_name}"

        username_field.send_keys(Keys.CONTROL + "a")
        username_field.send_keys(Keys.DELETE)
        username_field.send_keys(new_username)
        wait.until(lambda d: d.find_element(By.ID, "profile-username").get_attribute("value") == new_username)

        first_name_field.send_keys(Keys.CONTROL + "a")
        first_name_field.send_keys(Keys.DELETE)
        first_name_field.send_keys(new_first_name)
        wait.until(lambda d: d.find_element(By.ID, "profile-first-name").get_attribute("value") == new_first_name)

        last_name_field.send_keys(Keys.CONTROL + "a")
        last_name_field.send_keys(Keys.DELETE)
        last_name_field.send_keys(new_last_name)
        wait.until(lambda d: d.find_element(By.ID, "profile-last-name").get_attribute("value") == new_last_name)

        driver.execute_script("arguments[0].click();", notifications_toggle)

        save_btn = wait.until(EC.element_to_be_clickable((By.ID, "profile-save")))
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", save_btn)
        driver.execute_script("arguments[0].click();", save_btn)
        wait.until(EC.visibility_of_element_located((By.ID, "profile-success")))

        assert driver.find_element(
                By.ID, "profile-username"
            ).get_attribute("value") == new_username
        assert driver.find_element(
                By.ID, "profile-first-name"
            ).get_attribute("value") == new_first_name
        assert driver.find_element(
            By.ID, "profile-last-name"
        ).get_attribute("value") == new_last_name
        assert driver.find_element(
            By.ID, "profile-email-notifications"
        ).is_selected() != original_notifications
    
    finally: 
        username_field.send_keys(Keys.CONTROL + "a")
        username_field.send_keys(Keys.DELETE)
        username_field.send_keys(original_username)
        wait.until(lambda d: d.find_element(By.ID, "profile-username").get_attribute("value") == original_username)

        first_name_field.send_keys(Keys.CONTROL + "a")
        first_name_field.send_keys(Keys.DELETE)
        first_name_field.send_keys(original_first_name)
        wait.until(lambda d: d.find_element(By.ID, "profile-first-name").get_attribute("value") == original_first_name)

        last_name_field.send_keys(Keys.CONTROL + "a")
        last_name_field.send_keys(Keys.DELETE)
        last_name_field.send_keys(original_last_name)
        wait.until(lambda d: d.find_element(By.ID, "profile-last-name").get_attribute("value") == original_last_name)


        toggle = driver.find_element(By.ID, "profile-email-notifications")
        if toggle.is_selected() != original_notifications:
            driver.execute_script("arguments[0].click();", toggle)

        save_btn = wait.until(EC.element_to_be_clickable((By.ID, "profile-save")))
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", save_btn)
        driver.execute_script("arguments[0].click();", save_btn)
        wait.until(EC.visibility_of_element_located((By.ID, "profile-success")))





def test_invalid_profile_picture_shows_error(driver, base_url):
    """UC-15 ext 4a"""
    wait = WebDriverWait(driver, 15)
    login_as_citizen(driver, base_url, wait)

    fd, tmp_path = tempfile.mkstemp(suffix=".txt")

    try:
        with os.fdopen(fd, "wb") as tmp:
            tmp.write(b"not an image")

        upload_input = driver.find_element(By.ID, "profile-picture")
        upload_input.send_keys(tmp_path)
        driver.find_element(By.ID, "profile-save").click()

        error = wait.until(EC.visibility_of_element_located((By.ID, "profile-error")))
        assert error.is_displayed(), (
            "Expected an error message for an invalid profile picture upload"
        )
    finally:
        try:
            os.remove(tmp_path)
        except PermissionError:
            pass



def test_citizen_reply_to_message(driver, base_url):
    """UC-12"""
    wait = WebDriverWait(driver, 15)
    login_as_citizen(driver, base_url, wait)
    
    driver.get(f"{base_url}/dashboard")
    rows = wait.until(
    EC.presence_of_all_elements_located(
        (By.XPATH, "//*[starts-with(@id, 'my-report-row-')]")))
    assert len(rows) > 0, "Nessun report nella dashboard citizen"

    eligible_link = None
    for row in rows:
        row_id = row.get_attribute("id").replace("my-report-row-", "")
        status_cell = driver.find_elements(By.ID, f"my-report-row-{row_id}-status")
        if not status_cell:
            continue
        status_text = status_cell[0].text.strip().lower()
        if "pending approval" not in status_text:
            link = driver.find_elements(By.ID, f"my-report-row-{row_id}-open-link")
            if link:
                eligible_link = link[0]
                break

    driver.execute_script("arguments[0].click();", eligible_link)        
    reply_input = wait.until(EC.visibility_of_element_located((By.ID, "report-message-body")))
    reply_input.send_keys("Test reply")
    
    submit_reply = driver.find_element(By.ID, "report-message-submit")
    driver.execute_script("arguments[0].click();", submit_reply)
    
    wait.until(EC.presence_of_all_elements_located((By.XPATH, "//*[starts-with(@id, 'message-item-')]")))


def test_citizen_empty_reply_is_rejected(driver, base_url):
    """UC-12 ext-3a empty reply."""
    wait = WebDriverWait(driver, 15)
    login_as_citizen(driver, base_url, wait)

    driver.get(f"{base_url}/dashboard")
    my_report = wait.until(EC.presence_of_element_located((By.XPATH, "(//a[contains(@id, '-open-link')])[1]")))
    driver.execute_script("arguments[0].click();", my_report)

    reply_input = wait.until(EC.visibility_of_element_located((By.ID, "report-message-body")))
    reply_input.send_keys(Keys.CONTROL + "a")
    reply_input.send_keys(Keys.DELETE)

    driver.find_element(By.ID,"report-message-submit").click()

    is_invalid = driver.execute_script(
        "return !document.getElementById('report-message-body').checkValidity();"
    
    )
    assert is_invalid, "campo vuoto is invalid in HTML"
    assert "report-message-body" in driver.page_source

