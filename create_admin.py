import os
import sys
import django

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'myproject1.settings')
django.setup()

from adminpanel.models import AdminUser

def create_custom_admin():
    print("=== Create Your Custom Admin User ===\n")
    
    # Show existing admin users first
    print("📋 Existing Admin Users:")
    existing_admins = AdminUser.objects.all()
    if existing_admins:
        for i, admin in enumerate(existing_admins, 1):
            print(f"   {i}. Email: {admin.email}, Username: {admin.username}")
    else:
        print("   No existing admin users found.")
    
    print("\n" + "="*50)
    print("Enter your custom admin credentials:")
    
    # Get custom credentials from user
    while True:
        email = input("📧 Enter admin email: ").strip()
        if email:
            # Validate email format
            if "@" in email and "." in email:
                break
            else:
                print("❌ Please enter a valid email address!")
        else:
            print("❌ Email cannot be empty!")
    
    while True:
        username = input("👤 Enter admin username: ").strip()
        if username:
            break
        else:
            print("❌ Username cannot be empty!")
    
    while True:
        password = input("🔐 Enter admin password: ").strip()
        if password and len(password) >= 6:
            break
        else:
            print("❌ Password must be at least 6 characters long!")
    
    # Confirm creation
    print(f"\n🔍 Review your admin credentials:")
    print(f"   📧 Email: {email}")
    print(f"   👤 Username: {username}")
    print(f"   🔐 Password: {'*' * len(password)}")
    
    confirm = input("\n✅ Create this admin user? (y/n): ").strip().lower()
    
    if confirm not in ['y', 'yes']:
        print("❌ Admin creation cancelled.")
        return
    
    try:
        # Check if admin already exists
        if AdminUser.objects.filter(email=email).exists():
            print(f"\n❌ Error: Admin user with email '{email}' already exists!")
            
            # Ask if they want to update password
            update = input("🔄 Do you want to update the password for this user? (y/n): ").strip().lower()
            if update in ['y', 'yes']:
                admin = AdminUser.objects.get(email=email)
                admin.set_password(password)
                admin.username = username  # Update username too
                admin.is_superuser = True
                admin.save()
                print(f"✅ Password updated successfully for '{email}'!")
            else:
                print("❌ No changes made.")
                return
        else:
            # Create new admin user
            admin = AdminUser.objects.create_user(
                email=email,
                username=username,
                password=password
            )
            admin.is_superuser = True
            admin.save()
            
            print("\n🎉 Admin user created successfully!")
        
        print(f"\n📋 Your Admin Login Credentials:")
        print(f"   📧 Email: {email}")
        print(f"   👤 Username: {username}")
        print(f"   🔐 Password: {password}")
        print(f"\n🌐 Login URL: http://localhost:8000/adminpanel/login/")
        print("\n🚀 You can now login with these credentials!")

    except Exception as e:
        print(f"❌ Error creating admin user: {e}")

if __name__ == "__main__":
    try:
        create_custom_admin()
    except KeyboardInterrupt:
        print("\n\n❌ Operation cancelled by user.")
    except Exception as e:
        print(f"❌ An unexpected error occurred: {e}")