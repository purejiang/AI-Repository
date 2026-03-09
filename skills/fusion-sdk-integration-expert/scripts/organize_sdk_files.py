import os
import shutil
import json
import sys

def create_dirs(path):
    if not os.path.exists(path):
        os.makedirs(path)

def copy_dir(src, dst):
    """
    将目录从 src 复制到 dst。
    如果 dst 存在，则先将其删除以确保干净的复制。
    """
    if os.path.exists(src):
        if os.path.exists(dst):
            shutil.rmtree(dst)
        shutil.copytree(src, dst)
        print(f"  [OK] 复制 {src} -> {dst}")
    else:
        print(f"  [WARN] 源目录未找到: {src}")

def copy_file(src, dst):
    """
    将文件从 src 复制到 dst。
    """
    if os.path.exists(src):
        dst_dir = os.path.dirname(dst)
        create_dirs(dst_dir)
        shutil.copy2(src, dst)
        print(f"  [OK] 复制 {src} -> {dst}")
    else:
        print(f"  [WARN] 源文件未找到: {src}")

def copy_java_src_excluding_platform(src_root, dst_root):
    """
    复制 Java 源代码，排除 com/leniu/sdk/platform。
    """
    print(f"  [INFO] 正在将 Java 源代码从 {src_root} 复制到 {dst_root} (排除 platform)...")
    
    if not os.path.exists(src_root):
        print(f"  [WARN] Java 源代码根目录未找到: {src_root}")
        return

    platform_rel_path = os.path.join('com', 'leniu', 'sdk', 'platform')
    
    count = 0
    for root, dirs, files in os.walk(src_root):
        rel_path = os.path.relpath(root, src_root)
        
        if rel_path == platform_rel_path or rel_path.startswith(platform_rel_path + os.sep):
            continue
            
        if rel_path == os.path.dirname(platform_rel_path):
            platform_dir_name = os.path.basename(platform_rel_path)
            if platform_dir_name in dirs:
                dirs.remove(platform_dir_name)
        
        target_dir = os.path.join(dst_root, rel_path)
        
        if not os.path.exists(target_dir) and files:
            os.makedirs(target_dir)
            
        for file in files:
            src_file = os.path.join(root, file)
            dst_file = os.path.join(target_dir, file)
            shutil.copy2(src_file, dst_file)
            count += 1
            
    print(f"  [OK] 已复制 {count} 个 Java 文件。")

def main():
    if len(sys.argv) < 4:
        print("用法: python organize_sdk_files.py <module_path> <sdk_tag> <sdk_version>")
        print("示例: python organize_sdk_files.py channels/toutiao toutiao 1.0.0")
        sys.exit(1)

    module_path = os.path.abspath(sys.argv[1])
    sdk_tag = sys.argv[2]
    sdk_version = sys.argv[3]

    if not os.path.exists(module_path):
        print(f"错误: 模块路径不存在: {module_path}")
        sys.exit(1)

    bin_dir = os.path.join(module_path, 'bin')
    channel_platform_dir = os.path.join(bin_dir, 'channel_platform')
    lib_projects_dir = os.path.join(bin_dir, 'lib_projects')
    channel_config_dir = os.path.join(bin_dir, 'channel_config')

    print(f"==================================================")
    print(f"处理 SDK: {sdk_tag} | 版本: {sdk_version}")
    print(f"模块路径: {module_path}")
    print(f"输出 Bin 目录: {bin_dir}")
    print(f"==================================================")
    
    print("\n[1/3] 处理 Channel Platform...")
    
    platform_src = os.path.join(module_path, 'src', 'main', 'java', 'com', 'leniu', 'sdk', 'platform')
    platform_dst = os.path.join(channel_platform_dir, sdk_tag, sdk_version, 'src')
    
    if os.path.exists(platform_src):
        copy_dir(platform_src, platform_dst)
        
        platform_creater_path = os.path.join(platform_dst, 'PlatformCreater.java')
        sdk_platform_class_name = f"{sdk_tag.capitalize()}SdkPlatform"
        
        creater_content = f"""package com.leniu.sdk.platform;

import com.leniu.sdk.common.ThridPartyPlatform;

public class PlatformCreater {{
	
	public static ThridPartyPlatform createDefaultPlatform() {{
		return new LeNiuPlatform();
	}}

	public static ThridPartyPlatform createPlatform() {{
		return new {sdk_platform_class_name}();
	}}

}}
"""
        
        if os.path.exists(platform_creater_path):
            print(f"  [INFO] 正在更新 PlatformCreater.java: {platform_creater_path}")
            try:
                with open(platform_creater_path, 'r', encoding='utf-8') as f:
                    _ = f.read()
                
                with open(platform_creater_path, 'w', encoding='utf-8') as f:
                    f.write(creater_content)
                print(f"  [OK] 已修改 PlatformCreater.java 以返回 {sdk_platform_class_name}")
            except Exception as e:
                print(f"  [ERR] 修改 PlatformCreater.java 失败: {e}")
        else:
            print(f"  [INFO] 正在创建 PlatformCreater.java: {platform_creater_path}")
            try:
                with open(platform_creater_path, 'w', encoding='utf-8') as f:
                    f.write(creater_content)
                print(f"  [OK] 已创建 PlatformCreater.java 并包含 {sdk_platform_class_name}")
            except Exception as e:
                print(f"  [ERR] 创建 PlatformCreater.java 失败: {e}")

    else:
        print(f"  [WARN] Platform 源目录未找到: {platform_src}")

    print("\n[2/3] 处理 SDK Lib 项目...")
    
    sdk_lib_name = f"{sdk_tag}Sdk_Lib"
    sdk_lib_version_dir = os.path.join(lib_projects_dir, sdk_lib_name, sdk_version)
    
    java_src = os.path.join(module_path, 'src', 'main', 'java')
    java_dst = os.path.join(sdk_lib_version_dir, 'src')
    if os.path.exists(java_src):
        copy_java_src_excluding_platform(java_src, java_dst)
        
    assets_src = os.path.join(module_path, 'src', 'main', 'assets')
    assets_dst = os.path.join(sdk_lib_version_dir, 'assets')
    if os.path.exists(assets_src):
        copy_dir(assets_src, assets_dst)
        
    libs_src = os.path.join(module_path, 'libs')
    libs_dst = os.path.join(sdk_lib_version_dir, 'libs')
    if os.path.exists(libs_src):
        copy_dir(libs_src, libs_dst)
        
    res_src = os.path.join(module_path, 'src', 'main', 'res')
    res_dst = os.path.join(sdk_lib_version_dir, 'res')
    if os.path.exists(res_src):
        copy_dir(res_src, res_dst)
        
    gradle_src = os.path.join(module_path, 'build.gradle')
    gradle_dst = os.path.join(sdk_lib_version_dir, 'gradle_build_channel.gradle')
    copy_file(gradle_src, gradle_dst)

    manifest_src = os.path.join(module_path, 'src', 'main', 'AndroidManifest.xml')
    manifest_dst = os.path.join(sdk_lib_version_dir, 'AndroidManifest.xml')
    copy_file(manifest_src, manifest_dst)

    print("\n[3/3] 生成 Config JSON...")
    
    config_file_path = os.path.join(channel_config_dir, f"{sdk_tag}.json")
    create_dirs(channel_config_dir)
    
    placeholder_list = []
    params_xml_name = f"{sdk_tag}_params.xml"

    scan_dirs = [
        ('assets', os.path.join(sdk_lib_version_dir, 'assets')),
        ('res', os.path.join(sdk_lib_version_dir, 'res')),
        ('', os.path.join(sdk_lib_version_dir))
    ]

    import re
    placeholder_pattern = re.compile(r'\$\{([a-zA-Z0-9_]+)\}')

    for prefix, scan_dir in scan_dirs:
        if not os.path.exists(scan_dir):
            continue
            
        for root, _, files in os.walk(scan_dir):
            for file in files:
                if file.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.webp', '.so', '.jar', '.aar', '.mp3', '.wav', '.ogg')):
                    continue
                    
                if not file.lower().endswith(('.xml', '.ini', '.json', '.properties', '.cfg', '.txt')):
                    if not (prefix == '' and file == 'AndroidManifest.xml'):
                        continue

                file_path = os.path.join(root, file)
                try:
                    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read()
                        if placeholder_pattern.search(content):
                            rel_path = os.path.relpath(file_path, sdk_lib_version_dir)
                            rel_path = rel_path.replace(os.sep, '/')
                            entry_path = f"{sdk_lib_name}/{rel_path}"
                            
                            if entry_path not in placeholder_list:
                                placeholder_list.append(entry_path)
                                print(f"  [INFO] 在 {entry_path} 中发现占位符，已添加到配置。")
                except Exception as e:
                    print(f"  [WARN] 扫描文件 {file_path} 失败: {e}")

    config_data = {
        "lib": {
            "official": "LeNiuSdkOffical",
            "sdk": sdk_lib_name
        },
        "config": {}
    }
    
    if placeholder_list:
        config_data["placeholder"] = placeholder_list
    
    try:
        with open(config_file_path, 'w', encoding='utf-8') as f:
            json.dump(config_data, f, indent=2, ensure_ascii=False)
        print(f"  [OK] 已创建配置文件: {config_file_path}")
    except Exception as e:
        print(f"  [ERR] 写入配置文件失败: {e}")

    print("\n所有任务已完成。")

if __name__ == "__main__":
    main()
