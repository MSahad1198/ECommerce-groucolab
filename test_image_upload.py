#!/usr/bin/env python
"""
Test script to verify image upload functionality
"""
import os
import django
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from PIL import Image
from io import BytesIO

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'myproject1.settings')
django.setup()

from homepage.models import Product, Category

def create_test_image():
    """Create a small test image"""
    # Create a simple 100x100 red image
    img = Image.new('RGB', (100, 100), color='red')
    img_io = BytesIO()
    img.save(img_io, 'JPEG')
    img_io.seek(0)
    return img_io.getvalue()

def test_image_upload():
    """Test creating a product with an uploaded image"""
    # Get or create a category
    category, _ = Category.objects.get_or_create(
        name="Test Category",
        defaults={'description': 'Test category for image upload'}
    )
    
    # Create test image data
    image_data = create_test_image()
    image_file = SimpleUploadedFile(
        name='test_product.jpg',
        content=image_data,
        content_type='image/jpeg'
    )
    
    # Create product with image
    product = Product.objects.create(
        name="Test Product with Image",
        price=25.99,
        stock=10,
        available=True,
        category=category,
        image=image_file
    )
    
    print(f"Created product: {product.name}")
    print(f"Image field: {product.image}")
    print(f"Image URL: {product.get_image_url()}")
    print(f"Image path: {product.image.path if product.image else 'None'}")
    print(f"File exists: {os.path.exists(product.image.path) if product.image else 'N/A'}")
    
    return product

if __name__ == "__main__":
    try:
        product = test_image_upload()
        print("\n✅ Image upload test completed successfully!")
    except Exception as e:
        print(f"\n❌ Image upload test failed: {e}")
        import traceback
        traceback.print_exc()