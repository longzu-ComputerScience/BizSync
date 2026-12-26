import os

import uvicorn

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8600))
    print(f"BizSync: http://127.0.0.1:{port}")
    uvicorn.run("bizsync.main:app", host="127.0.0.1", port=port, log_level="warning")
