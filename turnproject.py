import os
import time
import re
from selenium import webdriver
from selenium.webdriver.common.by import By
from PIL import Image
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException

# ##### 여기를 수정하세요 (1/3): 기본 정보 설정 #####
# 1. 최종적으로 접속할 교재의 URL
TEXTBOOK_URL = "https://edu.ssafy.com/data/upload_files/crossUpload/openLrn/ebook/unzip/A2025090417523416100/index.html"
# 2. 로그인 페이지 URL
LOGIN_URL = "https://edu.ssafy.com/"
# 3. 이미지를 저장할 폴더 이름
IMAGE_FOLDER = "servlet0917"
# 4. (선택사항) 자동 감지 실패 시 사용할 기본 페이지 수
FALLBACK_TOTAL_PAGES = 50 

if not os.path.exists(IMAGE_FOLDER):
    os.makedirs(IMAGE_FOLDER)

options = webdriver.ChromeOptions()
driver = webdriver.Chrome(options=options)
driver.maximize_window()

# --- 1단계: 선 로그인 ---
driver.get(LOGIN_URL)

# ##### 여기를 수정하세요 (2/3): 로그인 및 준비 시간 #####
print(f"브라우저에서 로그인을 완료해주세요. 20초간 대기합니다...")
time.sleep(20) 

# --- 2단계: 후 이동 ---
print("로그인이 완료된 것으로 간주하고, 교재 페이지로 이동합니다...")
driver.get(TEXTBOOK_URL)

print("교재 로딩을 위해 3초간 대기합니다...")
time.sleep(3)

# --- 3단계: 총 페이지 수 자동 감지 ---
total_pages_detected = FALLBACK_TOTAL_PAGES
print("총 페이지 수를 자동으로 감지합니다...")
try:
    # '1 / 40' 이 표시된 요소의 Selector
    page_info_selector = "span.label-page"
    
    wait = WebDriverWait(driver, 10)
    page_info_element = wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, page_info_selector)))
    
    full_text = page_info_element.text # 예: "1 / 40"
    
    # 텍스트에서 숫자만 모두 추출합니다. (결과: ['1', '40'])
    numbers = re.findall(r'\d+', full_text)
    if numbers:
        # 가장 마지막에 나온 숫자를 총 페이지 수로 간주합니다.
        total_pages_detected = int(numbers[-1])
        print(f"성공! 자동으로 감지된 총 페이지 수: {total_pages_detected}")
    else:
        print("페이지 정보에서 숫자를 찾지 못했습니다. 기본값으로 진행합니다.")

except (TimeoutException, NoSuchElementException):
    print("총 페이지 수 요소를 찾지 못했습니다. 설정된 기본값으로 진행합니다.")
except Exception as e:
    print(f"페이지 수 감지 중 오류 발생: {e}. 설정된 기본값으로 진행합니다.")


print("자동 캡처를 시작합니다.")
captured_images = []

# 감지된 페이지 수만큼 반복합니다.
for i in range(total_pages_detected):
    page_num = i + 1
    print(f"{page_num} / {total_pages_detected} 페이지를 캡처하는 중...")

    try:
        wait = WebDriverWait(driver, 15)
        stable_selector = "div.book" 
        content_element = wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, stable_selector)))
        
        time.sleep(0.3)
        
        screenshot_path = os.path.join(IMAGE_FOLDER, f"page_{page_num:03d}.png")
        content_element.screenshot(screenshot_path)
        captured_images.append(screenshot_path)
        
        # ##### 여기를 수정하세요 (3/3): '다음' 버튼의 Selector #####
        next_button_selector = "body > div.toast.desktop.fullscreen-ability > aside > div.btn-toolbar > div.btn-group.navigate > button:nth-child(4)"
        next_button = driver.find_element(By.CSS_SELECTOR, next_button_selector)
        next_button.click()
        
    except (TimeoutException, NoSuchElementException):
        print(f"{page_num} 페이지에서 요소를 찾지 못했습니다. 마지막 페이지이거나 페이지 로딩에 문제가 있습니다.")
        break
    except Exception as e:
        print(f"{page_num} 페이지에서 알 수 없는 오류가 발생했습니다: {e}")
        break

driver.quit()
print("모든 페이지 캡처 완료!")

# --- PDF 변환 시작 ---
if captured_images:
    print("PDF 파일 변환을 시작합니다...")
    pdf_filename = f"{IMAGE_FOLDER}.pdf"
    image_list = [Image.open(p).convert('RGB') for p in captured_images[1:]]
    first_image = Image.open(captured_images[0]).convert('RGB')
    
    first_image.save(
        pdf_filename,
        save_all=True, 
        append_images=image_list
    )
    print(f"성공적으로 {pdf_filename} 파일을 생성했습니다.")
else:
    print("캡처된 이미지가 없어 PDF를 생성할 수 없습니다.")

