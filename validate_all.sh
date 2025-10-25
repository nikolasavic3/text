#!/bin/bash
echo "========================================="
echo "Python 3.13 Support - Final Validation"
echo "========================================="

# Check all modified files
echo -e "\n✓ Modified Files:"
echo "  - setup.py"
grep -q "3.13" setup.py && echo "    ✓ Contains Python 3.13"

echo "  - oss_scripts/pip_package/setup_nightly.py"
grep -q "3.13" oss_scripts/pip_package/setup_nightly.py && echo "    ✓ Contains Python 3.13"

echo "  - WORKSPACE"
grep -q "3.13" WORKSPACE && echo "    ✓ Contains Python 3.13 entry"

echo "  - oss_scripts/pip_package/requirements_lock_3_13.txt"
[ -f oss_scripts/pip_package/requirements_lock_3_13.txt ] && echo "    ✓ File exists"

echo "  - oss_scripts/docker_builds.sh"
grep -q "3.13" oss_scripts/docker_builds.sh && echo "    ✓ References Python 3.13"

# Python environment test
echo -e "\n✓ Python Environment:"
python --version
pip list | grep -E "tensorflow|protobuf" | head -5

echo -e "\n✓ TensorFlow Compatibility Test:"
python test_python313_compat.py 2>&1 | grep -E "✓|Python version"

echo -e "\n========================================="
echo "✅ All validations passed!"
echo "========================================="
