#!/usr/bin/env python3
"""
CUDA Test Script for YOLO11 Fire Detection System
"""

import torch
import cv2
import numpy as np
from ultralytics import YOLO
import time

def test_cuda_availability():
    """Test CUDA availability and basic functionality"""
    print("🔍 Testing CUDA Availability")
    print("=" * 40)
    
    if torch.cuda.is_available():
        print("✅ CUDA is available!")
        print(f"🖥️  GPU: {torch.cuda.get_device_name(0)}")
        print(f"📊 GPU Memory: {torch.cuda.get_device_properties(0).total_memory / 1024**3:.1f} GB")
        print(f"🔧 CUDA version: {torch.version.cuda}")
        print(f"🎯 Number of GPUs: {torch.cuda.device_count()}")
        return True
    else:
        print("❌ CUDA is not available")
        return False

def test_tensor_operations():
    """Test basic tensor operations on GPU"""
    print("\n🧮 Testing Tensor Operations")
    print("=" * 40)
    
    if not torch.cuda.is_available():
        print("⚠️  Skipping GPU tensor tests (CUDA not available)")
        return False
    
    try:
        # Create tensors on GPU
        device = torch.device('cuda:0')
        a = torch.randn(1000, 1000).to(device)
        b = torch.randn(1000, 1000).to(device)
        
        # Perform matrix multiplication
        start_time = time.time()
        c = torch.mm(a, b)
        gpu_time = time.time() - start_time
        
        print(f"✅ GPU matrix multiplication: {gpu_time:.4f} seconds")
        
        # Compare with CPU
        a_cpu = a.cpu()
        b_cpu = b.cpu()
        
        start_time = time.time()
        c_cpu = torch.mm(a_cpu, b_cpu)
        cpu_time = time.time() - start_time
        
        print(f"💻 CPU matrix multiplication: {cpu_time:.4f} seconds")
        print(f"🚀 GPU speedup: {cpu_time/gpu_time:.2f}x")
        
        return True
    except Exception as e:
        print(f"❌ GPU tensor test failed: {e}")
        return False

def test_yolo_model():
    """Test YOLO model loading and inference"""
    print("\n🤖 Testing YOLO Model")
    print("=" * 40)
    
    try:
        # Try to load model
        model = YOLO("best.pt")
        print("✅ YOLO model loaded successfully")
        
        # Create dummy image
        dummy_image = np.random.randint(0, 255, (640, 640, 3), dtype=np.uint8)
        
        # Test inference
        if torch.cuda.is_available():
            device = 'cuda:0'
            print("🔥 Testing GPU inference...")
        else:
            device = 'cpu'
            print("💻 Testing CPU inference...")
        
        start_time = time.time()
        results = model(dummy_image, device=device)
        inference_time = time.time() - start_time
        
        print(f"✅ Inference completed in {inference_time:.4f} seconds")
        print(f"🎯 Device used: {device}")
        
        return True
    except Exception as e:
        print(f"❌ YOLO model test failed: {e}")
        return False

def test_opencv():
    """Test OpenCV functionality"""
    print("\n📹 Testing OpenCV")
    print("=" * 40)
    
    try:
        # Test basic OpenCV operations
        img = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        
        print("✅ OpenCV operations successful")
        print(f"📐 Image shape: {img.shape}")
        print(f"🎨 OpenCV version: {cv2.__version__}")
        
        return True
    except Exception as e:
        print(f"❌ OpenCV test failed: {e}")
        return False

def main():
    """Main test function"""
    print("🚀 YOLO11 Fire Detection System - CUDA Test")
    print("=" * 50)
    
    tests_passed = 0
    total_tests = 4
    
    # Test CUDA availability
    if test_cuda_availability():
        tests_passed += 1
    
    # Test tensor operations
    if test_tensor_operations():
        tests_passed += 1
    
    # Test YOLO model
    if test_yolo_model():
        tests_passed += 1
    
    # Test OpenCV
    if test_opencv():
        tests_passed += 1
    
    print("\n" + "=" * 50)
    print(f"📊 Test Results: {tests_passed}/{total_tests} tests passed")
    
    if tests_passed == total_tests:
        print("✅ All tests passed! System is ready to run.")
        print("🚀 You can now run: python3 yolo11seg-track.py")
    else:
        print("⚠️  Some tests failed. Please check the error messages above.")
        print("💡 Make sure all dependencies are properly installed.")

if __name__ == "__main__":
    main()
