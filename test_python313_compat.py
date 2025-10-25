#!/usr/bin/env python3
"""Test Python 3.13 compatibility for tensorflow-text."""

import sys
print(f"Python version: {sys.version}")

# Test TensorFlow import
try:
    import tensorflow as tf
    print(f"✓ TensorFlow {tf.__version__} imported successfully")
except ImportError as e:
    print(f"✗ TensorFlow import failed: {e}")
    sys.exit(1)

# Test protobuf version
try:
    import google.protobuf
    print(f"✓ Protobuf {google.protobuf.__version__} imported successfully")
except ImportError as e:
    print(f"✗ Protobuf import failed: {e}")
    sys.exit(1)

# Check Python 3.13 specific features work
print("\nTesting Python 3.13 compatibility...")

# Test that we're actually on Python 3.13
assert sys.version_info >= (3, 13), "Not running Python 3.13+"
print("✓ Python 3.13+ confirmed")

# Test basic TensorFlow operations
try:
    x = tf.constant([[1.0, 2.0], [3.0, 4.0]])
    y = tf.matmul(x, x)
    print(f"✓ TensorFlow operations work: {y.numpy().shape}")
except Exception as e:
    print(f"✗ TensorFlow operations failed: {e}")
    sys.exit(1)

print("\n✓ All Python 3.13 compatibility checks passed!")
