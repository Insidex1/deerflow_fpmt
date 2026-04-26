import os

# ====================== 【请修改这里】 ======================
# 把这里改成你要修改的 文件夹名称（和脚本同级的那个文件夹）
TARGET_FOLDER_NAME = "fpmt_example"
# ===========================================================

def rename_files_to_md():
    # 获取脚本所在的目录（父目录）
    script_dir = os.path.dirname(os.path.abspath(__file__))
    # 拼接出 目标文件夹 的完整路径
    target_dir = os.path.join(script_dir, TARGET_FOLDER_NAME)

    # 检查文件夹是否存在
    if not os.path.exists(target_dir):
        print(f"❌ 错误：未找到文件夹 -> {target_dir}")
        print("请检查文件夹名称是否正确，且与脚本放在同一级目录！")
        return

    # 遍历目标文件夹内的所有内容
    for filename in os.listdir(target_dir):
        file_path = os.path.join(target_dir, filename)

        # 跳过子文件夹，只处理文件
        if os.path.isdir(file_path):
            continue

        # 拆分文件名和后缀
        file_name_without_ext, _ = os.path.splitext(filename)
        # 生成新文件名
        new_filename = f"{file_name_without_ext}.md"
        new_file_path = os.path.join(target_dir, new_filename)

        # 执行重命名
        os.rename(file_path, new_file_path)

    print(f"✅ 完成！已将【{TARGET_FOLDER_NAME}】文件夹内所有文件后缀改为 .md")

if __name__ == "__main__":
    rename_files_to_md()