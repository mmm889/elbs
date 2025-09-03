from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.keys import Keys
import time, re

def generate_code(name, prefix="PRF"):
    # Remove non-alphanumeric and take first 3 chars
    base = re.sub(r'[^A-Za-z0-9]', '', name)[:3].upper()
    timestamp = str(int(time.time()*1000))[-4:]
    return f"{prefix}{base}{timestamp}"

def run_lims_automation(header, subtests, discipline, groupe_parent, type_echantillon, type_contenant):
    log = []
    chrome_options = Options()
    chrome_options.add_argument("--start-maximized")
    driver = webdriver.Chrome(options=chrome_options)
    wait = WebDriverWait(driver, 10)
    
    try:
        #login
        driver.get("http://192.168.1.134:8080/LISAZYR/login.do")
        user = driver.find_element(By.NAME, "j_username")
        pas = driver.find_element(By.NAME, "j_password")
        user.send_keys("docteur")
        pas.send_keys("labolabo" + Keys.ENTER)
        time.sleep(2)
        # --- Créer un profil ---
        driver.get("http://192.168.1.134:8080/LISAZYR/createProfilAnalyse.do?dispatch=onInitCreate")
        profile_code = generate_code(header, prefix="PRF")

        try:
            time.sleep(2)
            wait.until(EC.visibility_of_element_located((By.NAME, "profilAnalyse.code"))).send_keys(profile_code)
            driver.find_element(By.NAME, "profilAnalyse.libelle").send_keys(header)
            
            wait.until(EC.element_to_be_clickable((By.NAME, "disciplineId")))
            Select(driver.find_element(By.NAME, "disciplineId")).select_by_visible_text(discipline)
            
            wait.until(EC.element_to_be_clickable((By.ID, "enregistrerBt"))).click()
            
            log.append(f"Profile '{header}' created with code {profile_code}")
        except Exception as e:
            log.append(f"Error creating profile: {e}")


        time.sleep(5)
        # --- Créer un groupe de parametre ---
        driver.get("http://192.168.1.134:8080/LISAZYR/createGroupeParametre.do?dispatch=onInitCreate")
        try:
            wait.until(EC.presence_of_element_located((By.NAME, "groupeParametre.intituleV"))).send_keys(header)
            Select(driver.find_element(By.NAME, "parentId")).select_by_visible_text(groupe_parent)
            Select(driver.find_element(By.NAME, "disciplineId")).select_by_visible_text(discipline)
            time.sleep(1)
            driver.find_element(By.ID, "enregistrerBt").click()
            log.append(f"Group '{header}' created")
        except Exception as e:
            log.append(f"Error creating group: {e}")
        time.sleep(5)
        # --- Rechercher profile ---
        driver.get("http://192.168.1.134:8080/LISAZYR/listProfilAnalyse.do?dispatch=onInitSearch")
        try:
            wait.until(EC.presence_of_element_located((By.NAME, "profilAnalyseCriteria.codeLike"))).send_keys(profile_code)
            driver.find_element(By.ID, "rechercherBt").click()
            wait.until(EC.element_to_be_clickable((By.XPATH, "/html/body/div[3]/div[2]/form/div/fieldset[2]/div/table/tbody/tr/td[4]/a"))).click()
            log.append("Opened profile for adding subtests")
            wait.until(EC.element_to_be_clickable((By.XPATH, "/html/body/div[3]/div[2]/form/div/div[2]/input[3]"))).click()
        except Exception as e:
            log.append(f"Error searching profile: {e}")

        # --- Loop over subtests ---
        for subtest_name, subtest_type in subtests:
            try:
                time.sleep(2)
                code_lis = generate_code(subtest_name, prefix="PAR")
                driver.find_element(By.NAME, "parametre.codeLIS").send_keys(code_lis)
                driver.find_element(By.NAME, "parametre.intituleV").send_keys(subtest_name)
                Select(driver.find_element(By.NAME, "typeEchantillionId")).select_by_visible_text(type_echantillon)
                Select(driver.find_element(By.NAME, "typeContenantId")).select_by_visible_text(type_contenant)
                Select(driver.find_element(By.NAME, "groupeParametreId")).select_by_visible_text(groupe_parent)
                Select(driver.find_element(By.NAME, "typeValeur")).select_by_visible_text(subtest_type.capitalize())
                
                time.sleep(2)
                driver.find_element(By.ID, "enregistrerBt").click()
                time.sleep(2)
                wait.until(EC.element_to_be_clickable((By.XPATH, "/html/body/div[3]/div[2]/form/div/div[2]/input[3]"))).click()
                
                log.append(f"Added parameter '{subtest_name}' ({subtest_type}) with code {code_lis}")
            except Exception as e:
                log.append(f"Error adding parameter '{subtest_name}': {e}")

    finally:
        driver.quit()
    
    return "\n".join(log)
