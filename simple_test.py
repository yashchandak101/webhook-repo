#!/usr/bin/env python3

with open('test_output.txt', 'w') as f:
    f.write("Testing Flask app creation...\n")
    
    try:
        from flask import Flask
        f.write("✓ Flask imported\n")
    except Exception as e:
        f.write(f"✗ Flask import failed: {e}\n")
    
    try:
        from app import create_app
        f.write("✓ create_app imported\n")
        
        app = create_app()
        f.write("✓ Flask app created successfully\n")
        
    except Exception as e:
        f.write(f"✗ create_app failed: {e}\n")
    
    f.write("Test completed!\n")
