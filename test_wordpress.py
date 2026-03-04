import pytest
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

# ─────────────────────────────────────────
# SETUP AND TEARDOWN
# ─────────────────────────────────────────
@pytest.fixture(scope="session")
def driver():
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service)
    driver.maximize_window()
    driver.get("https://wordpress.org/")
    yield driver
    driver.quit()

# ─────────────────────────────────────────
# MAIN TEST FUNCTION
# ─────────────────────────────────────────
def test_wordpress_automation(driver):

    wait = WebDriverWait(driver, 20)
    actions = ActionChains(driver)

    # ── STEP 1: Verify Homepage Title ──
    title = driver.title
    assert "WordPress" in title, f"Expected WordPress in title but got: {title}"
    print(f"\n✅ Step 1 Passed: Homepage title verified - {title}")

    # ── STEP 2: Hover Extend → Click Get WordPress ──
    time.sleep(2)
    extend = wait.until(EC.visibility_of_element_located(
        (By.XPATH, "/html/body/div/header/nav[1]/div/div/div/div/ul/li[4]/button/span")
    ))
    actions.move_to_element(extend).perform()
    time.sleep(1)

    get_wp = wait.until(EC.element_to_be_clickable(
        (By.CSS_SELECTOR, "a.global-header__desktop-get-wordpress.global-header__get-wordpress")
    ))
    get_wp.click()
    time.sleep(2)
    print("✅ Step 2 Passed: Hovered Extend and clicked Get WordPress")

    # ── STEP 3: Verify Get WordPress Header ──
    h1 = wait.until(EC.visibility_of_element_located((By.TAG_NAME, "h1")))
    header_text = h1.text.strip()
    assert "Get WordPress" in header_text, f"Expected 'Get WordPress' but got: {header_text}"
    print(f"✅ Step 3 Passed: Header verified - {header_text}")

    # ── STEP 4: Hover Community → Click Photo Directory ──
    time.sleep(2)
    community = wait.until(EC.visibility_of_element_located(
        (By.CSS_SELECTOR, "button[aria-label='Community submenu']")
    ))
    actions.move_to_element(community).perform()
    time.sleep(1)
    community.click()
    time.sleep(1)

    photo_dir = wait.until(EC.presence_of_element_located(
        (By.CSS_SELECTOR, "a[href='https://wordpress.org/photos/']")
    ))
    driver.execute_script("arguments[0].click();", photo_dir)
    wait.until(EC.url_contains("photos"))
    print("✅ Step 4 Passed: Hovered Community and clicked Photo Directory")

    # ── STEP 5: Search for a photo ──
    time.sleep(2)
    search = wait.until(EC.visibility_of_element_located(
        (By.XPATH, "//input[@id='wp-block-search__input-8']")
    ))
    search.clear()
    search.send_keys("nature\n")
    time.sleep(3)
    print("✅ Step 5 Passed: Searched for 'nature'")

    # ── STEP 6: Verify photos are displayed ──
    time.sleep(3)

    # Try main locator first
    images = driver.find_elements(
        By.XPATH, "//ul[contains(@class,'wp-block-post-template')]"
    )

    # Try alternative locator if main fails
    if len(images) == 0:
        images = driver.find_elements(
            By.XPATH, "//figure[contains(@class,'wp-block')]"
        )

    # Try another alternative
    if len(images) == 0:
        images = driver.find_elements(
            By.XPATH, "//article"
        )

    assert len(images) > 0, "Photos should be displayed but none found"
    print(f"✅ Step 6 Passed: Photos displayed - {len(images)} result(s) found")