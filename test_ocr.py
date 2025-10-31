import requests

def test_ocr():
    url = "http://localhost:8000/ocr/extract-text"
    
    # 使用真实的图片文件测试
    try:
        with open('test.jpg', 'rb') as f:
            files = {'file': f}
            response = requests.post(url, files=files)
        
        print("状态码:", response.status_code)
        print("响应内容:", response.text)
        
    except FileNotFoundError:
        print("错误：找不到 test.jpg 文件")
        print("请确保在项目根目录放置一个 test.jpg 图片文件")
    except Exception as e:
        print(f"请求失败: {e}")

if __name__ == "__main__":
    test_ocr()