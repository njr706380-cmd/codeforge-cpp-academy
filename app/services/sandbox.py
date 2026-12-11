import subprocess
import tempfile
import os

def run_cpp_code(code, test_input=None):
    filepath = None
    exe_path = None
    try:
        with tempfile.NamedTemporaryFile(suffix=".cpp", delete=False, mode='w') as f:
            f.write(code)
            filepath = f.name
            
        exe_path = filepath.replace('.cpp', '.out')
        
        # التجميع
        compile_proc = subprocess.run(
            ['clang++', '-std=c++17', filepath, '-o', exe_path], 
            capture_output=True, text=True, timeout=10
        )
        
        if compile_proc.returncode != 0:
            return {'success': False, 'output': compile_proc.stderr, 'type': 'compile_error'}
            
        # التنفيذ (بدون استخدام resource لتجنب انهيار أندرويد)
        run_proc = subprocess.run(
            [exe_path], 
            input=test_input,
            capture_output=True, text=True, 
            timeout=3
        )
        
        output = run_proc.stdout if run_proc.stdout else run_proc.stderr
        return {'success': True, 'output': output, 'type': 'success'}
        
    except subprocess.TimeoutExpired:
        return {'success': False, 'output': 'تجاوز البرنامج الوقت المسموح. ربما لديك حلقة لا نهائية.', 'type': 'timeout'}
    except Exception as e:
        return {'success': False, 'output': str(e), 'type': 'error'}
    finally:
        if filepath and os.path.exists(filepath): os.remove(filepath)
        if exe_path and os.path.exists(exe_path): os.remove(exe_path)
