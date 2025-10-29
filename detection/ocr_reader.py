import pytesseract
import cv2
import re
from utils.config import Config
from utils.logger import log_info, log_ocr_error
import os

class OCRReader:
    def __init__(self):
        try:
            tesseract_path = '/nix/store/v14yhii5s8vdrlqg3kklzqa92pxdqi4c-tesseract-5.5.0/bin/tesseract'
            if os.path.exists(tesseract_path):
                pytesseract.pytesseract.tesseract_cmd = tesseract_path
                log_info(f"Tesseract path set to: {tesseract_path}")
            else:
                log_info("Using default Tesseract path from PATH")
        except Exception as e:
            log_info(f"Using default Tesseract path: {str(e)}")
        
        self.custom_config = r'--oem 3 --psm 7 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'
        log_info("OCR Reader initialized")
    
    def preprocess_image(self, image):
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY) if len(image.shape) == 3 else image
        
        gray = cv2.bilateralFilter(gray, 11, 17, 17)
        
        _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        
        return thresh
    
    def clean_plate_text(self, text):
        text = text.upper().strip()
        
        text = re.sub(r'[^A-Z0-9]', '', text)
        
        if len(text) < 4 or len(text) > 15:
            return None
        
        return text
    
    def read_plate(self, image_path):
        try:
            image = cv2.imread(image_path)
            
            if image is None:
                log_ocr_error(f"Failed to load image: {image_path}", image_path)
                return None
            
            processed = self.preprocess_image(image)
            
            text = pytesseract.image_to_string(processed, config=self.custom_config)
            
            cleaned_text = self.clean_plate_text(text)
            
            if cleaned_text:
                log_info(f"OCR Success: {cleaned_text} from {image_path}")
                return cleaned_text
            else:
                log_ocr_error(f"No valid text extracted from {image_path}", image_path)
                return None
                
        except Exception as e:
            log_ocr_error(f"OCR Error: {str(e)}", image_path)
            return None
    
    def read_plate_from_image(self, image):
        try:
            if image is None:
                log_ocr_error("Invalid image provided to OCR", None)
                return None
            
            processed = self.preprocess_image(image)
            
            text = pytesseract.image_to_string(processed, config=self.custom_config)
            
            cleaned_text = self.clean_plate_text(text)
            
            if cleaned_text:
                log_info(f"OCR Success: {cleaned_text}")
                return cleaned_text
            else:
                log_ocr_error("No valid text extracted from image", None)
                return None
                
        except Exception as e:
            log_ocr_error(f"OCR Error: {str(e)}", None)
            return None

def test_ocr():
    reader = OCRReader()
    log_info("OCR reader test completed")
    return reader

if __name__ == "__main__":
    test_ocr()
