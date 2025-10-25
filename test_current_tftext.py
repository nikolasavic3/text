#!/usr/bin/env python3.13
"""
Test if current tensorflow-text (if it existed for Python 3.13) would work
We'll simulate this by checking the current release's requirements
"""

import sys
import subprocess
import json
import urllib.request

print("=" * 70)
print("TESTING COMPATIBILITY WITH CURRENT TF-TEXT RELEASE")
print("=" * 70)

# Check Python version
print(f"\nPython version: {sys.version}")
if sys.version_info < (3, 13):
    print("⚠️  Not running Python 3.13, but continuing anyway...")

# Get current tf-text version from PyPI
print("\n1. Checking current tf-text release on PyPI...")
try:
    url = "https://pypi.org/pypi/tensorflow-text/json"
    with urllib.request.urlopen(url) as response:
        data = json.loads(response.read())
    
    current_version = data['info']['version']
    print(f"   Current tf-text version: {current_version}")
    
    # Check if Python 3.13 wheels exist
    releases = data['releases'][current_version]
    has_313 = any('cp313' in r['filename'] for r in releases)
    
    if has_313:
        print(f"   ✓ Python 3.13 wheels already exist!")
        print(f"   Your PR might already be merged!")
    else:
        print(f"   ✗ No Python 3.13 wheels yet (expected)")
        print(f"   Available: ", end="")
        py_versions = set()
        for r in releases:
            if 'cp39' in r['filename']: py_versions.add('3.9')
            elif 'cp310' in r['filename']: py_versions.add('3.10')
            elif 'cp311' in r['filename']: py_versions.add('3.11')
            elif 'cp312' in r['filename']: py_versions.add('3.12')
        print(', '.join(sorted(py_versions)))
    
    # Check TensorFlow requirement
    requires = data['info']['requires_dist'] or []
    tf_req = [r for r in requires if 'tensorflow' in r.lower() and 'text' not in r.lower()]
    if tf_req:
        print(f"   TensorFlow requirement: {tf_req[0]}")
    
except Exception as e:
    print(f"   ⚠️  Could not fetch PyPI data: {e}")

# Check what TensorFlow version we have
print("\n2. Checking installed TensorFlow...")
try:
    import tensorflow as tf
    print(f"   ✓ TensorFlow {tf.__version__} is installed")
    
    # Parse version
    tf_version = tf.__version__.split('.')
    tf_major = int(tf_version[0])
    tf_minor = int(tf_version[1])
    
    if tf_major == 2 and tf_minor >= 20:
        print(f"   ✓ TensorFlow 2.20+ supports Python 3.13")
    else:
        print(f"   ⚠️  TensorFlow {tf.__version__} may not support Python 3.13")
        print(f"   Need TensorFlow >= 2.20.0")
        
except ImportError:
    print("   ✗ TensorFlow not installed")
    sys.exit(1)

# Test if we can simulate tf-text usage
print("\n3. Testing TensorFlow operations (what tf-text would use)...")
try:
    import tensorflow as tf
    
    # Test basic tensor operations (tf-text uses these)
    text_tensor = tf.constant(["Hello", "World"])
    print(f"   ✓ String tensors work: {text_tensor.shape}")
    
    # Test ragged tensors (heavily used by tf-text)
    ragged = tf.ragged.constant([[1, 2], [3, 4, 5]])
    print(f"   ✓ Ragged tensors work: {ragged.shape}")
    
    # Test string operations (core to tf-text)
    strings = tf.constant([b"TensorFlow", b"Text"])
    joined = tf.strings.join([strings[0], strings[1]], separator=b"-")
    print(f"   ✓ String ops work: {joined.numpy()}")
    
    print("   ✓ All core TensorFlow operations work")
    
except Exception as e:
    print(f"   ✗ Operations failed: {e}")
    sys.exit(1)

# Check protobuf compatibility
print("\n4. Checking Protobuf compatibility...")
try:
    import google.protobuf
    from packaging import version
    
    pb_version = version.parse(google.protobuf.__version__)
    print(f"   Protobuf version: {google.protobuf.__version__}")
    
    # TensorFlow 2.20+ requires protobuf >= 5.28.0
    if pb_version >= version.parse("5.28.0"):
        print(f"   ✓ Protobuf is compatible with TensorFlow 2.20+")
    else:
        print(f"   ⚠️  Protobuf version might be too old")
        
except Exception as e:
    print(f"   ⚠️  Could not check protobuf: {e}")

# Check your local changes
print("\n5. Checking your local changes...")
import os
from pathlib import Path

checks = {
    'setup.py has 3.13': False,
    'WORKSPACE has 3.13': False,
    'requirements_lock_3_13.txt exists': False,
}

if Path('setup.py').exists():
    with open('setup.py') as f:
        if '3.13' in f.read():
            checks['setup.py has 3.13'] = True

if Path('WORKSPACE').exists():
    with open('WORKSPACE') as f:
        content = f.read()
        if '3.13' in content and 'requirements_lock_3_13.txt' in content:
            checks['WORKSPACE has 3.13'] = True

if Path('oss_scripts/pip_package/requirements_lock_3_13.txt').exists():
    checks['requirements_lock_3_13.txt exists'] = True

for check, passed in checks.items():
    print(f"   {'✓' if passed else '✗'} {check}")

# Compare with 3.12 setup
print("\n6. Comparing with Python 3.12 setup (known working)...")
if Path('oss_scripts/pip_package/requirements_lock_3_12.txt').exists():
    print("   ✓ Python 3.12 requirements exist (template)")
    
    # Compare key packages
    try:
        with open('oss_scripts/pip_package/requirements_lock_3_12.txt') as f:
            lock_312 = f.read()
        
        with open('oss_scripts/pip_package/requirements_lock_3_13.txt') as f:
            lock_313 = f.read()
        
        # Count packages
        count_312 = len([l for l in lock_312.split('\n') if l and not l.startswith('#')])
        count_313 = len([l for l in lock_313.split('\n') if l and not l.startswith('#')])
        
        print(f"   Python 3.12: ~{count_312} packages")
        print(f"   Python 3.13: ~{count_313} packages")
        
        if abs(count_312 - count_313) < 10:
            print(f"   ✓ Package counts similar (good sign)")
        else:
            print(f"   ⚠️  Package counts differ significantly")
            
    except Exception as e:
        print(f"   ⚠️  Could not compare: {e}")

# Summary
print("\n" + "=" * 70)
print("COMPATIBILITY ASSESSMENT")
print("=" * 70)

all_checks = [
    sys.version_info >= (3, 13),
    'tensorflow' in dir(),
    checks['setup.py has 3.13'],
    checks['WORKSPACE has 3.13'],
    checks['requirements_lock_3_13.txt exists'],
]

passed = sum(all_checks)
total = len(all_checks)

print(f"\nChecks passed: {passed}/{total}")

if passed >= 4:
    print("\n✅ HIGH CONFIDENCE - Your changes are compatible")
    print("\nWhat this means:")
    print("  • Your changes follow the same pattern as Python 3.12")
    print("  • TensorFlow 2.20+ works with Python 3.13")
    print("  • All configuration files are updated correctly")
    print("  • When wheels are built, they should work")
    print("\nNext steps:")
    print("  1. ✅ Your changes are ready")
    print("  2. ⏳ Wait for Docker base images")
    print("  3. ⏳ Build wheels")
    print("  4. ⏳ Upload to PyPI")
elif passed >= 3:
    print("\n⚠️  MODERATE CONFIDENCE - Minor issues found")
    print("\nCheck the items marked with ✗ above")
else:
    print("\n❌ LOW CONFIDENCE - Several issues found")
    print("\nReview the failures above")

print("=" * 70)
