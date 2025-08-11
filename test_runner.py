#!/usr/bin/env python
"""
테스트 실행 스크립트
Django 테스트와 pytest를 모두 지원합니다.

사용법:
python test_runner.py              # 모든 테스트 실행
python test_runner.py accounts     # accounts 앱 테스트만 실행
python test_runner.py games        # games 앱 테스트만 실행
python test_runner.py integration  # 통합 테스트만 실행
python test_runner.py --coverage   # 커버리지와 함께 실행
"""

import os
import sys
import subprocess

def run_django_tests(app=None, coverage=False):
    """Django 기본 테스트 실행"""
    cmd = ['python', 'manage.py', 'test']
    
    if app:
        cmd.append(app)
    
    if coverage:
        cmd = ['coverage', 'run', '--source', '.'] + cmd[1:]
    
    print(f"실행 중: {' '.join(cmd)}")
    result = subprocess.run(cmd)
    
    if coverage and result.returncode == 0:
        print("\n커버리지 리포트 생성 중...")
        subprocess.run(['coverage', 'report'])
        subprocess.run(['coverage', 'html'])
        print("HTML 커버리지 리포트가 htmlcov/ 디렉토리에 생성되었습니다.")
    
    return result.returncode

def run_pytest(app=None, coverage=False):
    """pytest 실행"""
    cmd = ['python', '-m', 'pytest']
    
    if app:
        if app == 'integration':
            cmd.append('tests/test_integration.py')
        else:
            cmd.append(f'{app}/tests.py')
    
    if coverage:
        cmd.extend(['--cov=.', '--cov-report=html', '--cov-report=term'])
    
    cmd.extend(['-v', '--tb=short'])
    
    print(f"실행 중: {' '.join(cmd)}")
    return subprocess.run(cmd).returncode

def main():
    if len(sys.argv) > 1:
        if sys.argv[1] == '--help':
            print(__doc__)
            return 0
        
        coverage = '--coverage' in sys.argv
        apps = [arg for arg in sys.argv[1:] if not arg.startswith('--')]
        app = apps[0] if apps else None
        
        print("=== 어린이 수학 게임 백엔드 테스트 실행 ===\n")
        
        # Django 테스트 실행
        print("1. Django 테스트 실행")
        django_result = run_django_tests(app, coverage)
        
        print("\n" + "="*50 + "\n")
        
        # pytest 실행 (통합 테스트 포함)
        print("2. Pytest 실행")
        pytest_result = run_pytest(app, coverage and django_result == 0)
        
        print("\n=== 테스트 완료 ===")
        if django_result == 0 and pytest_result == 0:
            print("✅ 모든 테스트가 통과했습니다!")
            return 0
        else:
            print("❌ 일부 테스트가 실패했습니다.")
            return 1
    
    else:
        print("사용법: python test_runner.py [앱명] [--coverage]")
        print("예시:")
        print("  python test_runner.py accounts")
        print("  python test_runner.py games --coverage")
        print("  python test_runner.py integration")
        return 1

if __name__ == '__main__':
    sys.exit(main())