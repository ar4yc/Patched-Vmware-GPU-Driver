#!/usr/bin/env python3
import os

REPLACEMENTS_TEXT = {
    r"D:\build\ob\bora-24995795\gallium3d\svga\build_x86_64\src\gallium\winsys\vmware\wddm\vm3dgl64.pdb": 
        r"D:\build\ob\nvda-24995795\gallium3d\nv3d\build_x86_64\src\gallium\winsys\nvidia\wddm\nv3dgl64.pdb",
        
    r"D:\build\ob\bora-24995795\gallium3d\svga\build_x86\src\gallium\winsys\vmware\wddm\vm3dgl.pdb": 
        r"D:\build\ob\nvda-24995795\gallium3d\nv3d\build_x86_64\src\gallium\winsys\nvidia\wddm\nv3dgl.pdb",
        
    "VMware, Inc.": "NVIDIA, Inc.",
    "VMware SVGA 3DDevAPI Loader": "GTX 1660 SUPERDevAPI Loader",
    "VMware SVGA 3D": "GTX 1660 SUPER",
}

REPLACEMENTS_WITH_NULLS = [
    {
        "old": "Software\\VMware, Inc.\\VMware SVGA",
        "new": "Software\\NVIDIA, Inc.\\NVIDIA GPU",
        "len": 33
    },
    {
        "old": "VMware Virtual SVGA 3D Graphics Adapter",
        "new": "NVIDIA GeForce GTX 1660 SUPER",
        "len": 39
    },
    {
        "old": "VMware SVGA",
        "new": "NVIDIA GPU",
        "len": 11
    }
]

def prepare_bytecode_pairs():
    pairs = []
    
    for old_str, new_str in REPLACEMENTS_TEXT.items():
        # ASCII
        pairs.append((old_str.encode('ascii'), new_str.encode('ascii')))
        # Unicode (UTF-16LE)
        pairs.append((old_str.encode('utf-16le'), new_str.encode('utf-16le')))
        
    for item in REPLACEMENTS_WITH_NULLS:
        old_text = item["old"]
        new_text = item["new"]
        target_len = item["len"]
        
        old_b_ascii = old_text.encode('ascii')
        new_b_ascii = new_text.encode('ascii').ljust(target_len, b'\x00')
        pairs.append((old_b_ascii, new_b_ascii))
        
        old_b_uni = old_text.encode('utf-16le')
        new_b_uni = new_text.encode('utf-16le').ljust(target_len * 2, b'\x00')
        pairs.append((old_b_uni, new_b_uni))
        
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
        if len(old_bytes) != len(new_bytes):
            print(f"[!] Length mapping error: {len(old_bytes)} != {len(new_bytes)}")
            continue
            
        if old_bytes in content:
            count = content.count(old_bytes)
            content = content.replace(old_bytes, new_bytes)
            print(f"[+] [{os.path.basename(file_path)}] Found and replaced matches: {count}")
            modified = True

    if modified:
        try:
            with open(file_path, 'wb') as f:
                f.write(content)
            print(f"[✓] SUCCESS: File overwritten: {file_path}\n")
        except Exception as e:
            print(f"[-] Failed to save file {file_path}: {e}\n")

def main():
    print("[*] Initializing binary patcher...")
    byte_pairs = prepare_bytecode_pairs()
    
    target_extensions = ('.dll', '.sys')
    current_dir = os.path.dirname(os.path.abspath(__file__))
    print(f"[*] Scanning folder {current_dir} and subfolders...")
    
    file_count = 0
    for root, _, files in os.walk(current_dir):
        for file in files:
            if file.lower().endswith(target_extensions) and file != os.path.basename(__file__):
                file_path = os.path.join(root, file)
                file_count += 1
                process_file(file_path, byte_pairs)
                
    print(f"[*] Done. Total files checked: {file_count}")

if __name__ == "__main__":
    main()