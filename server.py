from flask import Flask, jsonify, send_from_directory, request
import subprocess
import os
import winreg

app = Flask(__name__)

CONFIG_FILE = 'office_path.cfg'
DEFAULT_OFFICE_PATH = r"C:\Program Files\Microsoft Office\root\Office16"

OFFICE_PROGRAMS = {
    "excel": {"name": "Microsoft Excel", "executable": "EXCEL.EXE"},
    "word": {"name": "Microsoft Word", "executable": "WINWORD.EXE"},
    "powerpoint": {"name": "Microsoft PowerPoint", "executable": "POWERPNT.EXE"},
    "onenote": {"name": "Microsoft OneNote", "executable": "ONENOTE.EXE"}
}

def load_office_path():
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, 'r') as f:
                path = f.read().strip()
                if path and os.path.isdir(path):
                    return path
        except Exception:
            pass
    return DEFAULT_OFFICE_PATH

def save_office_path(path):
    try:
        with open(CONFIG_FILE, 'w') as f:
            f.write(path)
        return True
    except Exception:
        return False

def is_configured():
    return os.path.exists(CONFIG_FILE)

OFFICE_PATH = load_office_path()

def get_office_version():
    try:
        key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, 
                            r"SOFTWARE\Microsoft\Office\ClickToRun\Configuration")
        version, _ = winreg.QueryValueEx(key, "VersionToReport")
        winreg.CloseKey(key)
        return version
    except Exception:
        try:
            key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, 
                                r"SOFTWARE\Microsoft\Office\16.0\Common\InstallRoot")
            path, _ = winreg.QueryValueEx(key, "Path")
            winreg.CloseKey(key)
            return "16.0 (Office 2016/2019/365)"
        except Exception:
            return "Unknown Version"

def get_office_status():
    status = {}
    for key, info in OFFICE_PROGRAMS.items():
        exe_path = os.path.join(OFFICE_PATH, info["executable"])
        status[key] = {
            "name": info["name"],
            "installed": os.path.exists(exe_path),
            "path": exe_path
        }
    return status

@app.route('/api/configured')
def api_configured():
    return jsonify({"configured": is_configured(), "path": OFFICE_PATH})

@app.route('/api/configure', methods=['POST'])
def api_configure():
    global OFFICE_PATH
    data = request.get_json()
    path = data.get('path', '').strip()
    
    if not path:
        return jsonify({"success": False, "message": "Path cannot be empty"}), 400
    
    if not os.path.isdir(path):
        return jsonify({"success": False, "message": "Invalid directory path"}), 400
    
    if save_office_path(path):
        OFFICE_PATH = path
        return jsonify({"success": True, "message": "Office path configured successfully"})
    else:
        return jsonify({"success": False, "message": "Failed to save configuration"}), 500

@app.route('/api/status')
def api_status():
    return jsonify({
        "office_version": get_office_version(),
        "office_path": OFFICE_PATH,
        "programs": get_office_status()
    })

@app.route('/api/launch/<program>')
def api_launch(program):
    if program not in OFFICE_PROGRAMS:
        return jsonify({"success": False, "message": "Unknown Program"}), 400
    
    exe_path = os.path.join(OFFICE_PATH, OFFICE_PROGRAMS[program]["executable"])
    if not os.path.exists(exe_path):
        return jsonify({"success": False, "message": "Not Installed"}), 404
    
    try:
        subprocess.Popen([exe_path], shell=True)
        return jsonify({"success": True, "message": f"Starting {OFFICE_PROGRAMS[program]['name']}"})
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

if __name__ == '__main__':
    import warnings
    warnings.filterwarnings('ignore')
    app.run(host='127.0.0.1', port=5000, debug=False)
