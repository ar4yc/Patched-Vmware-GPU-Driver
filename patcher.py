#!/usr/bin/env python3
import os

REPLACEMENTS = {
    r"D:\build\ob\bora-24995795\gallium3d\svga\build_x86_64\src\gallium\winsys\vmware\wddm\vm3dgl64.pdb": 
        r"D:\build\ob\nvda-24995795\gallium3d\nv3d\build_x86_64\src\gallium\winsys\nvidia\wddm\nv3dgl64.pdb",
        
    r"D:\build\ob\bora-24995795\gallium3d\svga\build_x86\src\gallium\winsys\vmware\wddm\vm3dgl.pdb": 
        r"D:\build\ob\nvda-24995795\gallium3d\nv3d\build_x86_64\src\gallium\winsys\nvidia\wddm\nv3dgl.pdb",
        
    "VMware Virtual SVGA 3D Graphics Adapter": "NVIDIA GeForce GTX 1660 SUPER",
    "Software\\VMware, Inc.\\VMware SVGA": "Software\\NVIDIA, Inc.\\NVIDIA GPU",
    
    "VMware SVGA 3DDevAPI Loader": "GTX 1660 SUPERDevAPI Loader",
    "VMware SVGA 3D": "GTX 1660 SUPER",
    "VMware, Inc.": "NVIDIA, Inc.",
    "VMware SVGA": "NVIDIA GPU",
}

def prepare_bytecode_pairs():
    pairs = []
    
    sorted_replacements = sorted(REPLACEMENTS.items(), key=lambda x: len(x[0]), reverse=True)
    
    for old_str, new_str in sorted_replacements:
        old_ascii = old_str.encode('ascii')
        new_ascii = new_str.encode('ascii')
        
        if len(new_ascii) > len(old_ascii):
            new_ascii_padded = new_ascii[:len(old_ascii)]
        else:
            new_ascii_padded = new_ascii.ljust(len(old_ascii), b'\x00')
        pairs.append((old_ascii, new_ascii_padded))
            
        old_utf16 = old_str.encode('utf-16le')
        new_utf16 = new_str.encode('utf-16le')
        
        if len(new_utf16) > len(old_utf16):
            new_utf16_padded = new_utf16[:len(old_utf16)]
        else:
            new_utf16_padded = new_utf16.ljust(len(old_utf16), b'\x00')
        pairs.append((old_utf16, new_utf16_padded))
            
    return pairs

def process_file(file_path, byte_pairs):
    try:
        with open(file_path, 'rb') as f:
            content = f.read()
    except Exception as e:
        print(f"[-] Error reading {file_path}: {e}")
        return

    modified = False
    for old_bytes, new_bytes in byte_pairs:
        if old_bytes in content:
            count = content.count(old_bytes)
            content = content.replace(old_bytes, new_bytes)
            print(f"[+] [{os.path.basename(file_path)}] Replaced matches: {count}")
            modified = True

    if modified:
        try:
            with open(file_path, 'wb') as f:
                f.write(content)
            print(f"[✓] SUCCESS: File overwritten: {file_path}\n")
        except Exception as e:
            print(f"[-] Failed to save file {file_path}: {e}\n")

def main():
    current_dir = os.path.dirname(os.path.abspath(__file__))
    target_dir = input(f"Enter target directory path (Press Enter for current dir '{current_dir}'): ").strip()
    
    if not target_dir:
        target_dir = current_dir
        
    if not os.path.isdir(target_dir):
        print(f"[-] Error: '{target_dir}' is not a valid directory.")
        return

    print("[*] Initializing binary patcher...")
    byte_pairs = prepare_bytecode_pairs()
        
    target_extensions = ('.dll', '.sys')
    print(f"[*] Scanning directory {target_dir} and subdirectories...")
    
    file_count = 0
    for root, _, files in os.walk(target_dir):
        for file in files:
            if file.lower().endswith(target_extensions) and file != os.path.basename(__file__):
                file_path = os.path.join(root, file)
                file_count += 1
                process_file(file_path, byte_pairs)
                
    print(f"[*] Done. Total files checked: {file_count}")

if __name__ == "__main__":
    main()
