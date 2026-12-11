from app import create_app
from config import Config

app = create_app()

if __name__ == "__main__":
    # تشغيل وضع التصحيح لعرض الأخطاء بالتفصيل
    app.run(host="0.0.0.0", port=5000, debug=True)
