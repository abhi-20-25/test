#!/usr/bin/env python3
"""
CUDA Installation Helper
Helps install CUDA-compatible PyTorch for GPU acceleration
"""

import subprocess
import sys
import platform

def check_cuda_availability():
    """Check if CUDA is available"""
    try:
        import torch
        cuda_available = torch.cuda.is_available()
        if cuda_available:
            cuda_version = torch.version.cuda
            device_count = torch.cuda.device_count()
            print(f"✅ CUDA is available!")
            print(f"   Version: {cuda_version}")
            print(f"   Devices: {device_count}")
            for i in range(device_count):
                device_name = torch.cuda.get_device_name(i)
                print(f"   Device {i}: {device_name}")
            return True
        else:
            print("❌ CUDA is not available")
            return False
    except ImportError:
        print("❌ PyTorch is not installed")
        return False

def get_system_info():
    """Get system information"""
    print("🖥️ System Information:")
    print(f"   OS: {platform.system()} {platform.release()}")
    print(f"   Python: {sys.version}")
    print(f"   Architecture: {platform.machine()}")

def install_cuda_pytorch():
    """Install CUDA-compatible PyTorch"""
    print("📦 Installing CUDA-compatible PyTorch...")
    
    # Determine CUDA version and install appropriate PyTorch
    try:
        # Try to get CUDA version from nvidia-smi
        result = subprocess.run(['nvidia-smi'], capture_output=True, text=True)
        if result.returncode == 0:
            # Parse CUDA version from nvidia-smi output
            output = result.stdout
            if 'CUDA Version:' in output:
                cuda_version = output.split('CUDA Version:')[1].split('\n')[0].strip()
                print(f"   Detected CUDA version: {cuda_version}")
                
                # Map CUDA version to PyTorch index URL
                if '11.8' in cuda_version:
                    index_url = "https://download.pytorch.org/whl/cu118"
                elif '11.7' in cuda_version:
                    index_url = "https://download.pytorch.org/whl/cu117"
                elif '11.6' in cuda_version:
                    index_url = "https://download.pytorch.org/whl/cu116"
                else:
                    index_url = "https://download.pytorch.org/whl/cu118"  # Default
            else:
                index_url = "https://download.pytorch.org/whl/cu118"  # Default
        else:
            index_url = "https://download.pytorch.org/whl/cu118"  # Default
    except:
        index_url = "https://download.pytorch.org/whl/cu118"  # Default
    
    print(f"   Using PyTorch index: {index_url}")
    
    try:
        # Uninstall existing PyTorch
        print("   Uninstalling existing PyTorch...")
        subprocess.run([sys.executable, "-m", "pip", "uninstall", "torch", "torchvision", "-y"], 
                      capture_output=True)
        
        # Install CUDA PyTorch
        print("   Installing CUDA PyTorch...")
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", 
            "torch", "torchvision", 
            "--index-url", index_url
        ])
        
        print("✅ CUDA PyTorch installed successfully!")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing CUDA PyTorch: {e}")
        return False

def install_cpu_pytorch():
    """Install CPU-only PyTorch"""
    print("📦 Installing CPU-only PyTorch...")
    
    try:
        # Uninstall existing PyTorch
        print("   Uninstalling existing PyTorch...")
        subprocess.run([sys.executable, "-m", "pip", "uninstall", "torch", "torchvision", "-y"], 
                      capture_output=True)
        
        # Install CPU PyTorch
        print("   Installing CPU PyTorch...")
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", 
            "torch", "torchvision", 
            "--index-url", "https://download.pytorch.org/whl/cpu"
        ])
        
        print("✅ CPU PyTorch installed successfully!")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing CPU PyTorch: {e}")
        return False

def check_nvidia_driver():
    """Check if NVIDIA driver is installed"""
    try:
        result = subprocess.run(['nvidia-smi'], capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ NVIDIA driver is installed")
            return True
        else:
            print("❌ NVIDIA driver not found")
            return False
    except FileNotFoundError:
        print("❌ nvidia-smi not found - NVIDIA driver may not be installed")
        return False

def main():
    """Main installation function"""
    print("🖥️ CUDA Installation Helper")
    print("=" * 40)
    
    get_system_info()
    print()
    
    # Check current CUDA status
    print("🔍 Checking current CUDA status...")
    cuda_available = check_cuda_availability()
    print()
    
    if cuda_available:
        print("✅ CUDA is already working! No installation needed.")
        return
    
    # Check NVIDIA driver
    print("🔍 Checking NVIDIA driver...")
    nvidia_available = check_nvidia_driver()
    print()
    
    if nvidia_available:
        print("📦 NVIDIA driver found. Installing CUDA PyTorch...")
        if install_cuda_pytorch():
            print("\n🔍 Verifying installation...")
            if check_cuda_availability():
                print("🎉 CUDA installation successful!")
            else:
                print("⚠️ CUDA installation may have failed. Trying CPU version...")
                install_cpu_pytorch()
    else:
        print("⚠️ NVIDIA driver not found. Installing CPU-only PyTorch...")
        install_cpu_pytorch()
    
    print("\n📋 Installation Summary:")
    print("   - Run 'python test_camera.py' to test the system")
    print("   - Run 'python heatmap_main.py' to start heatmap detection")
    print("   - Check README.md for detailed instructions")

if __name__ == "__main__":
    main()
