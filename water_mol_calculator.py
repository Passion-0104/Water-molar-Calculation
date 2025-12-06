import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
from matplotlib import rcParams
import os
from datetime import datetime

# 尝试导入tkinter，如果失败则设置标志
try:
    import tkinter as tk
    from tkinter import filedialog
    TKINTER_AVAILABLE = True
except ImportError:
    TKINTER_AVAILABLE = False

# Nature期刊标准图表设置
rcParams['font.family'] = 'sans-serif'
rcParams['font.sans-serif'] = ['Arial', 'Helvetica', 'DejaVu Sans', 'SimHei']
rcParams['font.size'] = 8          # Nature标准基础字体大小
rcParams['axes.linewidth'] = 0.8   # Nature标准坐标轴线宽
rcParams['axes.unicode_minus'] = False
rcParams['xtick.major.size'] = 3   # 刻度线长度
rcParams['ytick.major.size'] = 3
rcParams['xtick.major.width'] = 0.8 # 刻度线宽度
rcParams['ytick.major.width'] = 0.8
rcParams['lines.markersize'] = 4   # 默认标记大小
rcParams['lines.linewidth'] = 1.0  # 默认线宽
rcParams['patch.linewidth'] = 0.5  # 图例边框线宽

class WaterMolCalculator:
    def __init__(self):
        self.R = 8.314  # 理想气体常数 J/(mol·K)
        self.results = []
    
    def calculate_moles(self, h2o_ppm, pressure_pa, temperature_k, total_volume_m3):
        """
        计算水的摩尔数
        
        参数:
        h2o_ppm: 水含量 (ppm)
        pressure_pa: 压强 (Pa)
        temperature_k: 温度 (K)
        total_volume_m3: 总气体体积 (m³)
        
        返回:
        水的摩尔数
        """
        # 步骤1: 计算体积比例
        x_h2o = h2o_ppm / 1_000_000
        
        # 步骤2: 计算水的气体体积
        v_h2o = x_h2o * total_volume_m3
        
        # 步骤3: 使用理想气体方程计算摩尔数
        # n = (P × V_H2O) / (R × T)
        moles = (pressure_pa * v_h2o) / (self.R * temperature_k)
        
        return moles, x_h2o, v_h2o
    
    def choose_from_all_csv_files(self):
        """从当前目录的所有CSV文件中选择"""
        # 获取当前目录下所有CSV文件
        all_csv_files = []
        try:
            for file in os.listdir('.'):
                if file.endswith('.csv'):
                    all_csv_files.append(file)
        except Exception as e:
            print(f"读取目录时出错: {e}")
            return False
        
        if not all_csv_files:
            print("❌ 当前目录下没有找到任何CSV文件")
            return False
        
        print(f"\n📁 选择数据文件 ({len(all_csv_files)} 个可用)")
        for i, file in enumerate(all_csv_files, 1):
            print(f"{i}. {file}")
        
        while True:
            try:
                choice = input(f"\n请选择要导入的文件 (1-{len(all_csv_files)}): ").strip()
                choice_num = int(choice)
                if 1 <= choice_num <= len(all_csv_files):
                    selected_file = all_csv_files[choice_num - 1]
                    print(f"已选择文件: {selected_file}")
                    return self.import_data_from_file(selected_file)
                else:
                    print(f"请输入 1-{len(all_csv_files)} 之间的数字")
            except ValueError:
                print("请输入有效的数字")
    
    def import_data_from_file(self, filename):
        """从CSV文件导入数据"""
        try:
            if not os.path.exists(filename):
                print(f"错误：找不到文件 {filename}")
                return False
            
            # 清空之前的结果数据，避免累积
            self.results = []
            
            # 读取CSV文件
            df = pd.read_csv(filename, encoding='utf-8-sig')
            
            print(f"=== 从文件 {filename} 导入数据 ===")
            print(f"共找到 {len(df)} 组数据\n")
            
            total_moles_sum = 0
            
            for index, row in df.iterrows():
                try:
                    # 读取数据
                    group_name = str(row['组别'])
                    condition = str(row['条件名称']) if pd.notna(row['条件名称']) else f'Group {index+1}'
                    h2o_ppm = float(row['水含量(ppm)'])
                    pressure_bar = float(row['压强(Bar)'])
                    temperature_c = float(row['温度(°C)'])
                    total_volume_m3 = float(row['总体积(m³)'])
                    remark = str(row['备注']) if '备注' in row and pd.notna(row['备注']) else ''
                    
                    print(f"--- 第 {index+1} 组数据: {condition} ---")
                    print(f"水含量: {h2o_ppm} ppm")
                    print(f"压强: {pressure_bar} Bar")
                    print(f"温度: {temperature_c} °C")
                    print(f"总体积: {total_volume_m3} m³")
                    if remark:
                        print(f"备注: {remark}")
                    
                    # 转换压强从Bar到Pa
                    pressure_pa = pressure_bar * 100000
                    
                    # 转换温度为开尔文
                    temperature_k = temperature_c + 273.15
                    
                    # 计算摩尔数
                    moles, x_h2o, v_h2o = self.calculate_moles(
                        h2o_ppm, pressure_pa, temperature_k, total_volume_m3
                    )
                    
                    # 累加摩尔数
                    total_moles_sum += moles
                    
                    # 保存结果
                    self.results.append({
                        '组别': f'组{index+1}',
                        '条件': condition,
                        '水含量(ppm)': h2o_ppm,
                        '压强(Bar)': pressure_bar,
                        '压强(Pa)': pressure_pa,
                        '温度(°C)': temperature_c,
                        '温度(K)': temperature_k,
                        '总体积(m³)': total_volume_m3,
                        '体积比例': x_h2o,
                        '水的体积(m³)': v_h2o,
                        '摩尔数(mol)': moles,
                        '备注': remark
                    })
                    
                    print(f"计算结果: {moles:.6f} mol\n")
                    
                except (ValueError, KeyError) as e:
                    print(f"第 {index+1} 行数据格式错误: {e}")
                    continue
            
            # 自动添加总和组
            print(f"--- 总和组（自动计算）---")
            print(f"所有组摩尔量总和: {total_moles_sum:.6f} mol\n")
            
            self.results.append({
                '组别': f'组{len(self.results)+1}',
                '条件': 'Total Sum',
                '水含量(ppm)': '-',
                '压强(Bar)': '-',
                '压强(Pa)': '-',
                '温度(°C)': '-',
                '温度(K)': '-',
                '总体积(m³)': '-',
                '体积比例': '-',
                '水的体积(m³)': '-',
                '摩尔数(mol)': total_moles_sum,
                '备注': '所有组的摩尔量总和'
            })
            
            print(f"成功导入 {len(df)} 组数据！")
            return True
            
        except Exception as e:
            print(f"导入数据时出错: {e}")
            return False
    
    def save_results(self, filename='water_mol_results.csv'):
        """保存结果到CSV文件"""
        if self.results:
            df = pd.DataFrame(self.results)
            df.to_csv(filename, index=False, encoding='utf-8-sig')
            print(f"结果已保存到 {filename}")
            return df
        return None
    
    def customize_chart_settings(self):
        """图表自定义设置"""
        print("\n=== 图表自定义设置 ===")
        
        # 默认设置
        settings = {
            'title': 'Molar Amount of Water Vapor',
            'xlabel': 'Sample Groups',
            'ylabel': 'Molar Amount (mol)',
            'color': '#4A90E2',
            'show_values': True,
            'figure_size': (8, 6),
            'title_fontsize': 14,
            'label_fontsize': 12,
            'value_fontsize': 11,
            'filename': 'water_mol_chart'
        }
        
        print("🎨 请自定义图表文字内容（直接回车使用默认值）:")
        
        # 图表标题
        title = input(f"图表标题 [{settings['title']}]: ").strip()
        if title:
            old_title = settings['title']
            settings['title'] = title
            print(f"✅ 标题已从 '{old_title}' 更改为 '{settings['title']}'")
        else:
            print(f"🔄 保持默认标题: '{settings['title']}'")
        
        # X轴标签
        xlabel = input(f"X轴标签 [{settings['xlabel']}]: ").strip()
        if xlabel:
            old_xlabel = settings['xlabel']
            settings['xlabel'] = xlabel
            print(f"✅ X轴标签已从 '{old_xlabel}' 更改为 '{settings['xlabel']}'")
        else:
            print(f"🔄 保持默认X轴标签: '{settings['xlabel']}'")
        
        # Y轴标签
        ylabel = input(f"Y轴标签 [{settings['ylabel']}]: ").strip()
        if ylabel:
            old_ylabel = settings['ylabel']
            settings['ylabel'] = ylabel
            print(f"✅ Y轴标签已从 '{old_ylabel}' 更改为 '{settings['ylabel']}'")
        else:
            print(f"🔄 保持默认Y轴标签: '{settings['ylabel']}'")
        
        # 文件名默认与标题一致
        safe_title = settings['title'].replace(' ', '_').replace('/', '_').replace('\\', '_')
        safe_title = ''.join(c for c in safe_title if c.isalnum() or c in ['_', '-'])
        settings['filename'] = safe_title
        
        print(f"\n=== 设置总结 ===")
        print(f"📊 标题: {settings['title']}")
        print(f"📋 X轴: {settings['xlabel']}")
        print(f"📋 Y轴: {settings['ylabel']}")
        print(f"🎨 颜色: 蓝色 (默认)")
        print(f"📏 尺寸: 论文标准 (8×6)")
        print(f"📊 显示数值: 是")
        print(f"💾 文件名: {settings['filename']}")
        
        return settings
    
    def plot_results(self, custom_settings=None, quick_mode=False):
        """绘制柱状图"""
        if not self.results:
            print("没有数据可以绘制！")
            return
        
        # 获取自定义设置
        if custom_settings is None:
            if quick_mode:
                settings = {
                    'title': 'Molar Amount of Water Vapor',
                    'xlabel': 'Sample Groups',
                    'ylabel': 'Molar Amount (mol)',
                    'color': '#4A90E2',
                    'show_values': True,
                    'figure_size': (8, 6),
                    'title_fontsize': 14,
                    'label_fontsize': 12,
                    'value_fontsize': 11,
                    'filename': 'water_mol_chart'
                }
            else:
                settings = self.customize_chart_settings()
        else:
            settings = custom_settings
        
        # 提取数据
        groups = []
        for i, result in enumerate(self.results):
            if '条件' in result and result['条件'] != '-':
                groups.append(result['条件'])
            else:
                groups.append(f'Group {i+1}')
        
        moles = [result['摩尔数(mol)'] for result in self.results]
        
        # 创建图形
        plt.figure(figsize=settings['figure_size'])
        
        # 绘制柱状图
        bars = plt.bar(groups, moles, color=settings['color'], alpha=0.8, 
                      edgecolor='black', linewidth=0.8)
        
        # 设置图形属性
        print(f"🎨 正在应用图表设置...")
        print(f"   标题: {settings['title']}")
        print(f"   X轴: {settings['xlabel']}")
        print(f"   Y轴: {settings['ylabel']}")
        
        plt.title(settings['title'], fontsize=settings['title_fontsize'], 
                 fontweight='bold', pad=15)
        plt.xlabel(settings['xlabel'], fontsize=settings['label_fontsize'], 
                  fontweight='bold')
        plt.ylabel(settings['ylabel'], fontsize=settings['label_fontsize'], 
                  fontweight='bold')
        
        # 设置网格
        plt.grid(axis='y', alpha=0.3, linestyle='-', linewidth=0.5)
        
        # 在柱子上显示数值
        if settings['show_values']:
            for bar, mole in zip(bars, moles):
                height = bar.get_height()
                plt.text(bar.get_x() + bar.get_width()/2., height,
                        f'{mole:.2e}', ha='center', va='bottom', 
                        fontsize=settings['value_fontsize'], fontweight='bold')
        
        # 设置坐标轴刻度字体大小
        if len(groups) > 4:
            plt.xticks(fontsize=10, rotation=45, ha='right')
        else:
            plt.xticks(fontsize=11)
        plt.yticks(fontsize=11)
        
        # 设置y轴为科学计数法
        plt.ticklabel_format(style='scientific', axis='y', scilimits=(0,0))
        
        # 调整布局
        plt.tight_layout()
        
        # 保存图片
        png_filename = f"{settings['filename']}.png"
        pdf_filename = f"{settings['filename']}.pdf"
        plt.savefig(png_filename, dpi=300, bbox_inches='tight', 
                   facecolor='white', edgecolor='none')
        plt.savefig(pdf_filename, dpi=300, bbox_inches='tight', 
                   facecolor='white', edgecolor='none')
        print(f"Charts saved as {png_filename} and {pdf_filename}")
        
        # 显示图形
        plt.show()
        
        return settings
    
    def display_summary(self):
        """显示计算摘要"""
        if not self.results:
            return
        
        print("\n=== 计算结果摘要 ===")
        print("组别\t\t水含量(ppm)\t压强(Bar)\t温度(°C)\t总体积(m³)\t摩尔数(mol)")
        print("-" * 80)
        
        for result in self.results:
            pressure_display = f"{result['压强(Bar)']:.3f}" if result['压强(Bar)'] != '-' else '-'
            h2o_display = f"{result['水含量(ppm)']:.2f}" if result['水含量(ppm)'] != '-' else '-'
            temp_display = f"{result['温度(°C)']:.1f}" if result['温度(°C)'] != '-' else '-'
            vol_display = f"{result['总体积(m³)']:.3f}" if result['总体积(m³)'] != '-' else '-'
            
            print(f"{result['组别']}\t\t{h2o_display}\t\t{pressure_display}\t\t"
                  f"{temp_display}\t\t{vol_display}\t\t{result['摩尔数(mol)']:.6f}")
            
            # 如果有备注，显示备注
            if '备注' in result and result['备注'] and result['备注'] != '':
                print(f"\t备注: {result['备注']}")
        
        # 统计信息
        moles_values = [result['摩尔数(mol)'] for result in self.results]
        print(f"\n统计信息:")
        print(f"最大摩尔数: {max(moles_values):.6f} mol")
        print(f"最小摩尔数: {min(moles_values):.6f} mol")
        print(f"平均摩尔数: {np.mean(moles_values):.6f} mol")
        print(f"总摩尔数: {sum(moles_values):.6f} mol")

class MultiFileLineplotSystem:
    def __init__(self):
        self.R = 8.314  # 理想气体常数 J/(mol·K)
        self.error_params = {}
        self.data_files = []
        self.processed_data = []
        
    def input_error_parameters(self):
        """输入误差参数的界面"""
        print("\n=== 误差参数输入 ===")
        print("请输入以下误差值（百分比）：")
        print("注意：气体常数 R 无误差，因此不需要输入\n")
        
        try:
            # 压力误差
            pressure_error = float(input("压力误差（Pressure Error, %）："))
            self.error_params['pressure'] = pressure_error / 100  # 转换为小数
            
            # 体积误差
            volume_error = float(input("体积误差（Volume Error, %）："))
            self.error_params['volume'] = volume_error / 100
            
            # 温度误差
            temperature_error = float(input("温度误差（Temperature Error, %）："))
            self.error_params['temperature'] = temperature_error / 100
            
            # 计算总误差
            total_error = abs(self.error_params['pressure']) + abs(self.error_params['volume']) + abs(self.error_params['temperature'])
            self.error_params['total'] = total_error
            
            print(f"\n✅ 误差参数输入完成：")
            print(f"   压力误差：±{pressure_error}%")
            print(f"   体积误差：±{volume_error}%")
            print(f"   温度误差：±{temperature_error}%")
            print(f"   总误差：±{total_error*100:.2f}%")
            
            return True
            
        except ValueError:
            print("❌ 输入错误，请输入有效的数值！")
            return False
    
    def select_multiple_files(self):
        """选择多个文件"""
        print("\n=== 多文件选择 ===")
        print("支持的文件格式：CSV (.csv), Excel (.xlsx, .xls)")
        
        if TKINTER_AVAILABLE:
            choice = input("选择文件方式：\n1. 使用图形界面选择\n2. 手动输入文件路径\n请选择 (1/2): ").strip()
            
            if choice == '1':
                return self.select_files_gui()
            elif choice == '2':
                return self.select_files_manual()
            else:
                print("无效选择")
                return False
        else:
            print("🔧 tkinter未安装，将使用手动输入模式")
            return self.select_files_manual()
    
    def select_files_gui(self):
        """使用GUI选择文件"""
        if not TKINTER_AVAILABLE:
            print("❌ tkinter不可用，请使用手动输入模式")
            return self.select_files_manual()
            
        try:
            root = tk.Tk()
            root.withdraw()  # 隐藏主窗口
            
            # 选择多个文件
            file_paths = filedialog.askopenfilenames(
                title="选择数据文件",
                filetypes=[
                    ("CSV files", "*.csv"),
                    ("Excel files", "*.xlsx *.xls"),
                    ("All supported", "*.csv *.xlsx *.xls"),
                    ("All files", "*.*")
                ]
            )
            
            root.destroy()
            
            if file_paths:
                self.data_files = list(file_paths)
                print(f"✅ 已选择 {len(self.data_files)} 个文件：")
                for i, file_path in enumerate(self.data_files, 1):
                    filename = os.path.basename(file_path)
                    print(f"   {i}. {filename}")
                return True
            else:
                print("❌ 未选择任何文件")
                return False
                
        except Exception as e:
            print(f"❌ 文件选择失败：{e}")
            print("🔄 切换到手动输入模式...")
            return self.select_files_manual()
    
    def select_files_manual(self):
        """智能文件选择"""
        print("\n=== 智能文件选择 ===")
        
        # 扫描当前目录及子目录中的数据文件
        available_files = self.scan_data_files()
        
        if not available_files:
            print("❌ 当前目录中没有找到任何数据文件")
            print("   支持的格式：.csv, .xlsx, .xls")
            return False
        
        print(f"📂 找到 {len(available_files)} 个数据文件：")
        print("-" * 60)
        
        # 显示文件列表
        for i, file_info in enumerate(available_files, 1):
            filepath = file_info['path']
            filename = file_info['name']
            size_kb = file_info['size_kb']
            mtime = file_info['mtime']
            
            print(f"{i:2d}. {filename}")
            print(f"    📁 路径: {filepath}")
            print(f"    📊 大小: {size_kb:.1f}KB | 📅 修改时间: {mtime}")
            print()
        
        print("-" * 60)
        print("💡 选择方式：")
        print("   • 单个文件：输入编号，如 '3'")
        print("   • 多个文件：用逗号分隔，如 '1,3,5'")
        print("   • 连续文件：用短横线，如 '2-6'")
        print("   • 全部文件：输入 'all'")
        print("   • 演示文件：输入 'demo'（仅选择demo_series_开头的文件）")
        print("   • 取消选择：输入 'cancel'")
        
        while True:
            choice = input(f"\n请选择文件 (1-{len(available_files)}): ").strip().lower()
            
            if choice == 'cancel':
                print("已取消文件选择")
                return False
            
            try:
                selected_indices = self.parse_file_selection(choice, len(available_files))
                
                if not selected_indices:
                    print("❌ 无效选择，请重新输入")
                    continue
                
                # 获取选中的文件
                selected_files = [available_files[i-1]['path'] for i in selected_indices]
                
                # 显示选择结果
                print(f"\n✅ 已选择 {len(selected_files)} 个文件：")
                for i, filepath in enumerate(selected_files, 1):
                    filename = os.path.basename(filepath)
                    print(f"   {i}. {filename}")
                
                # 确认选择
                confirm = input(f"\n确认选择这 {len(selected_files)} 个文件？(y/n): ").lower().strip()
                if confirm in ['y', 'yes', '是', '1']:
                    self.data_files = selected_files
                    return True
                else:
                    print("请重新选择文件...")
                    continue
                    
            except Exception as e:
                print(f"❌ 解析选择时出错：{e}")
                print("请检查输入格式并重试")
                continue
    
    def scan_data_files(self):
        """扫描目录中的数据文件"""
        supported_extensions = ('.csv', '.xlsx', '.xls')
        files_info = []
        
        # 扫描当前目录
        for item in os.listdir('.'):
            if os.path.isfile(item) and item.lower().endswith(supported_extensions):
                try:
                    stat = os.stat(item)
                    import time
                    files_info.append({
                        'path': item,
                        'name': item,
                        'size_kb': stat.st_size / 1024,
                        'mtime': time.strftime('%Y-%m-%d %H:%M', time.localtime(stat.st_mtime))
                    })
                except:
                    files_info.append({
                        'path': item,
                        'name': item,
                        'size_kb': 0,
                        'mtime': 'Unknown'
                    })
        
        # 按文件名排序，演示文件优先
        def sort_key(file_info):
            name = file_info['name'].lower()
            if name.startswith('demo_series_'):
                return (0, name)  # 演示文件排在前面
            elif name.startswith('data_series'):
                return (1, name)  # 数据文件其次
            else:
                return (2, name)  # 其他文件最后
        
        files_info.sort(key=sort_key)
        return files_info
    
    def parse_file_selection(self, choice, max_num):
        """解析文件选择输入"""
        if choice == 'all':
            return list(range(1, max_num + 1))
        
        if choice == 'demo':
            # 查找演示文件的索引
            demo_indices = []
            available_files = self.scan_data_files()
            for i, file_info in enumerate(available_files, 1):
                if file_info['name'].lower().startswith('demo_series_'):
                    demo_indices.append(i)
            return demo_indices
        
        # 解析数字选择
        indices = []
        parts = choice.replace(' ', '').split(',')
        
        for part in parts:
            if '-' in part:
                # 处理范围选择，如 "2-5"
                try:
                    start, end = map(int, part.split('-'))
                    if 1 <= start <= end <= max_num:
                        indices.extend(range(start, end + 1))
                    else:
                        raise ValueError(f"范围 {part} 超出有效范围")
                except ValueError as e:
                    print(f"⚠️  无效范围 '{part}': {e}")
                    continue
            else:
                # 处理单个数字
                try:
                    num = int(part)
                    if 1 <= num <= max_num:
                        indices.append(num)
                    else:
                        print(f"⚠️  数字 '{num}' 超出有效范围 (1-{max_num})")
                except ValueError:
                    print(f"⚠️  无效数字 '{part}'")
                    continue
        
        # 去重并排序
        return sorted(list(set(indices)))
    
    def read_and_process_files(self):
        """读取并处理多个文件"""
        if not self.data_files:
            print("❌ 没有选择文件")
            return False
        
        print(f"\n=== 读取 {len(self.data_files)} 个数据文件 ===")
        
        self.processed_data = []
        
        for i, file_path in enumerate(self.data_files):
            filename = os.path.basename(file_path)
            print(f"\n📂 正在读取文件 {i+1}/{len(self.data_files)}: {filename}")
            
            try:
                # 根据文件扩展名选择读取方法
                if file_path.lower().endswith('.csv'):
                    df = pd.read_csv(file_path, encoding='utf-8-sig')
                elif file_path.lower().endswith(('.xlsx', '.xls')):
                    df = pd.read_excel(file_path)
                else:
                    # 尝试CSV格式
                    df = pd.read_csv(file_path, encoding='utf-8-sig')
                
                print(f"   📊 数据维度：{df.shape[0]} 行 × {df.shape[1]} 列")
                print(f"   📋 列名：{list(df.columns)}")
                
                # 检查必要的列
                if self.validate_data_structure(df, filename):
                    # 计算摩尔数和误差
                    processed_df = self.calculate_moles_with_errors(df, filename)
                    
                    self.processed_data.append({
                        'filename': filename,
                        'filepath': file_path,
                        'data': processed_df,
                        'original_data': df
                    })
                    
                    print(f"   ✅ 文件处理成功")
                else:
                    print(f"   ❌ 文件格式不符合要求，跳过")
                    
            except Exception as e:
                print(f"   ❌ 读取文件失败：{e}")
                continue
        
        if self.processed_data:
            print(f"\n✅ 成功处理 {len(self.processed_data)} 个文件")
            return True
        else:
            print("\n❌ 没有成功处理任何文件")
            return False
    
    def validate_data_structure(self, df, filename):
        """验证数据结构"""
        required_columns = ['水含量(ppm)', '压强(Bar)', '温度(°C)', '总体积(m³)']
        
        # 检查是否包含必要的列
        missing_columns = []
        for col in required_columns:
            if col not in df.columns:
                missing_columns.append(col)
        
        if missing_columns:
            print(f"   ⚠️  缺少必要列：{missing_columns}")
            print(f"   💡 当前列名：{list(df.columns)}")
            
            # 尝试智能匹配列名
            matched_columns = self.smart_column_matching(df.columns, required_columns)
            if matched_columns:
                print(f"   🔍 尝试智能匹配列名...")
                return True
            return False
        
        return True
    
    def smart_column_matching(self, actual_columns, required_columns):
        """智能匹配列名"""
        # 简单的列名匹配逻辑
        column_mapping = {}
        
        for req_col in required_columns:
            for actual_col in actual_columns:
                if '水' in req_col and ('水' in actual_col or 'H2O' in actual_col or 'ppm' in actual_col):
                    column_mapping[req_col] = actual_col
                elif '压强' in req_col and ('压强' in actual_col or '压力' in actual_col or 'pressure' in actual_col.lower() or 'bar' in actual_col.lower()):
                    column_mapping[req_col] = actual_col
                elif '温度' in req_col and ('温度' in actual_col or 'temperature' in actual_col.lower() or '°C' in actual_col):
                    column_mapping[req_col] = actual_col
                elif '体积' in req_col and ('体积' in actual_col or 'volume' in actual_col.lower() or 'm³' in actual_col):
                    column_mapping[req_col] = actual_col
        
        return column_mapping if len(column_mapping) >= 3 else None
    
    def calculate_moles_with_errors(self, df, filename):
        """计算摩尔数和误差"""
        processed_df = df.copy()
        
        # 添加时间索引（如果没有的话）
        if 'time' not in processed_df.columns and 'Time' not in processed_df.columns and '时间' not in processed_df.columns:
            processed_df['time'] = range(len(processed_df))
        
        moles_list = []
        error_upper_list = []
        error_lower_list = []
        
        for index, row in processed_df.iterrows():
            try:
                # 提取数据
                h2o_ppm = float(row['水含量(ppm)'])
                pressure_bar = float(row['压强(Bar)'])
                temperature_c = float(row['温度(°C)'])
                total_volume_m3 = float(row['总体积(m³)'])
                
                # 转换单位
                pressure_pa = pressure_bar * 100000  # Bar to Pa
                temperature_k = temperature_c + 273.15  # °C to K
                
                # 计算摩尔数
                x_h2o = h2o_ppm / 1_000_000
                v_h2o = x_h2o * total_volume_m3
                moles = (pressure_pa * v_h2o) / (self.R * temperature_k)
                
                # 计算误差范围
                # 使用用户提供的计算方法：
                # 上限：n * (1+ΔP) * (1+ΔV) / (1-ΔT)
                # 下限：n * (1-ΔP) * (1-ΔV) / (1+ΔT)
                
                dp = self.error_params['pressure']
                dv = self.error_params['volume']
                dt = self.error_params['temperature']
                
                upper_bound = moles * (1 + dp) * (1 + dv) / (1 - dt)
                lower_bound = moles * (1 - dp) * (1 - dv) / (1 + dt)
                
                moles_list.append(moles)
                error_upper_list.append(upper_bound - moles)  # 上误差
                error_lower_list.append(moles - lower_bound)  # 下误差
                
            except (ValueError, KeyError) as e:
                print(f"   ⚠️  第 {index+1} 行数据处理失败：{e}")
                moles_list.append(np.nan)
                error_upper_list.append(np.nan)
                error_lower_list.append(np.nan)
        
        # 添加计算结果到数据框
        processed_df['moles'] = moles_list
        processed_df['error_upper'] = error_upper_list
        processed_df['error_lower'] = error_lower_list
        processed_df['filename'] = filename
        
        return processed_df
    
    def plot_comparison_with_errorbars(self):
        """绘制带误差棒的对比折线图"""
        if not self.processed_data:
            print("❌ 没有处理后的数据可以绘制")
            return False
        
        print("\n🎨 正在生成带误差棒的对比折线图...")
        
        # 准备数据结构
        all_conditions = set()
        file_summaries = {}
        
        # 收集所有条件名称和计算文件总和
        for data_entry in self.processed_data:
            filename = data_entry['filename']
            df = data_entry['data']
            
            # 获取条件名称
            if '条件' in df.columns:
                conditions = df['条件'].tolist()
            elif '条件名称' in df.columns:
                conditions = df['条件名称'].tolist()
            else:
                conditions = [f'Point {i+1}' for i in range(len(df))]
            
            all_conditions.update(conditions)
            
            # 计算该文件的总和及误差
            valid_mask = ~np.isnan(df['moles'])
            total_moles = df['moles'][valid_mask].sum()
            total_error_upper = np.sqrt((df['error_upper'][valid_mask] ** 2).sum())
            total_error_lower = np.sqrt((df['error_lower'][valid_mask] ** 2).sum())
            
            file_summaries[filename] = {
                'total_moles': total_moles,
                'error_upper': total_error_upper,
                'error_lower': total_error_lower,
                'conditions': conditions,
                'moles_list': df['moles'].tolist(),
                'error_upper_list': df['error_upper'].tolist(),
                'error_lower_list': df['error_lower'].tolist()
            }
        
        # 创建Nature期刊标准图形 (双栏宽度：173mm = 6.81英寸，高度调整为更合适的比例)
        plt.figure(figsize=(6.81, 5.0))
        
        # Nature期刊标准颜色（保守、专业的颜色搭配）
        colors = ['#000000', '#E31A1C', '#1F78B4', '#33A02C', '#FF7F00', 
                 '#6A3D9A', '#B15928', '#A6CEE3', '#FDBF6F', '#CAB2D6']
        line_styles = ['-', '--', '-.', ':', '-']
        marker = 'o'  # 统一使用圆形标记
        
        # 准备X轴：所有条件 + Sum (按温度范围排序)
        def extract_start_temperature(condition_str):
            """从条件字符串中提取起始温度用于排序"""
            import re
            # 匹配温度范围格式，如 "20°C to 90°C" 或 "20-90" 等
            match = re.search(r'(\d+)', str(condition_str))
            if match:
                return int(match.group(1))
            return 0  # 默认值
        
        # 按起始温度排序条件列表
        all_conditions_list = sorted(list(all_conditions), key=extract_start_temperature)
        x_labels = all_conditions_list + ['Sum']
        x_positions = np.arange(len(x_labels))
        
        # 为每个文件绘制折线
        for i, data_entry in enumerate(self.processed_data):
            filename = data_entry['filename']
            summary = file_summaries[filename]
            
            # 为每个条件准备数据（包括Sum）
            y_values = []
            error_upper_values = []
            error_lower_values = []
            
            # 添加各条件的数据
            for condition in all_conditions_list:
                if condition in summary['conditions']:
                    idx = summary['conditions'].index(condition)
                    y_values.append(summary['moles_list'][idx])
                    error_upper_values.append(summary['error_upper_list'][idx])
                    error_lower_values.append(summary['error_lower_list'][idx])
                else:
                    y_values.append(0)
                    error_upper_values.append(0)
                    error_lower_values.append(0)
            
            # 添加Sum数据
            y_values.append(summary['total_moles'])
            error_upper_values.append(summary['error_upper'])
            error_lower_values.append(summary['error_lower'])
            
            # 绘制带误差棒的折线图
            color = colors[i % len(colors)]
            line_style = line_styles[i % len(line_styles)]
            
            plt.errorbar(x_positions, y_values, 
                        yerr=[error_lower_values, error_upper_values],
                        label=filename.replace('.csv', ''),
                        color=color, 
                        linestyle=line_style,
                        linewidth=1.0,  # Nature标准：细线条
                        marker=marker,  # 统一使用圆形标记
                        markersize=4,   # Nature标准：小标记
                        capsize=3,      # Nature标准：小误差棒帽
                        capthick=0.8,   # Nature标准：细误差棒帽
                        elinewidth=0.8, # Nature标准：细误差线
                        alpha=0.9,
                        markerfacecolor=color,
                        markeredgecolor='white',
                        markeredgewidth=0.5)
        
                # 设置图表属性 (Nature期刊标准字体大小，适配新的高度比例)
        plt.title('Comparison of Water Vapor Concentration with Error Bars', 
                  fontsize=11, fontweight='bold', pad=15)
        plt.xlabel('Experimental Conditions and Total', fontsize=10, fontweight='normal')
        plt.ylabel('Molar Amount (mol)', fontsize=10, fontweight='normal')
        
        # 设置X轴 (Nature标准：调整为适合新比例的字体)
        plt.xticks(x_positions, x_labels, rotation=45, ha='right', fontsize=8)
        plt.yticks(fontsize=8)
        
        # 添加垂直分隔线，分开条件和Sum (更细的线)
        if len(all_conditions_list) > 0:
            plt.axvline(x=len(all_conditions_list)-0.5, color='gray', 
                       linestyle='--', alpha=0.6, linewidth=0.8)
            plt.text(len(all_conditions_list)-0.5, plt.ylim()[1]*0.9, 'Individual | Total', 
                    ha='center', fontsize=7, style='italic', alpha=0.8)
        
        # 设置科学计数法
        plt.ticklabel_format(style='scientific', axis='y', scilimits=(0,0))
        
        # 添加网格 (Nature标准：细网格)
        plt.grid(True, alpha=0.2, linestyle='-', linewidth=0.3)
        
        # 添加图例 (Nature标准：适配新比例的图例)
        legend = plt.legend(loc='upper left', fontsize=8, 
                          title='Data Files', title_fontsize=9,
                          frameon=True, fancybox=False, shadow=False, 
                          framealpha=0.95, facecolor='white', edgecolor='black')
        legend.get_frame().set_linewidth(0.5)  # 设置图例边框线宽
        
        # 调整布局 (Nature标准：适配新比例的布局)
        plt.tight_layout(pad=0.8)
        
        # 保存图表 (Nature期刊标准 - 仅PNG格式)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'nature_style_comparison_{timestamp}.png'
        
        # Nature标准：高质量PNG (600 DPI)
        plt.savefig(filename, dpi=600, bbox_inches='tight', 
                   facecolor='white', edgecolor='none',
                   pad_inches=0.02)  # 最小边距
        
        print(f"✅ Nature标准图表已保存为：{filename}")
        print(f"   📐 尺寸: 6.81×4.0英寸 (Nature双栏标准)")
        print(f"   🎨 分辨率: 600 DPI (期刊发表标准)")
        
        # 显示统计信息
        print(f"\n📊 统计信息：")
        for filename, summary in file_summaries.items():
            print(f"   {filename}: {summary['total_moles']:.6e} mol (±{summary['error_upper']:.6e})")
        
        # 显示图表
        plt.show()
        
        return True


    
    def run_system(self):
        """运行完整的多文件折线图对比系统"""
        print("🚀 带误差棒的多文件折线图对比绘图系统")
        print("=" * 50)
        
        # 步骤1：输入误差参数
        if not self.input_error_parameters():
            return False
        
        # 步骤2：选择多个文件
        if not self.select_multiple_files():
            return False
        
        # 步骤3：读取和处理文件
        if not self.read_and_process_files():
            return False
        
        # 步骤4：绘制对比图表
        if not self.plot_comparison_with_errorbars():
            return False
        
        print("\n🎉 多文件折线图对比系统运行完成！")
        return True

class ExcelSpecificRangeSystem:
    """专门处理Excel特定单元格范围的系统"""
    
    def __init__(self):
        self.excel_file = None
        self.processed_data = []
    
    def read_volume_result_data(self):
        """读取Volume_result.xlsx文件的特定数据"""
        try:
            # 读取n_calculated工作表
            df = pd.read_excel('Volume_result.xlsx', sheet_name='n_calculated')
            print(f"✅ 成功读取Volume_result.xlsx文件")
            print(f"   📊 数据维度：{df.shape}")
            
            # 提取四个实验系列的数据
            # 根据您的描述：
            # I2-I5: 实验系列1 from Yi (行索引0-3)
            # I6-I9: 实验系列2 from Yi (行索引4-7) 
            # I10-I13: 实验系列1 from Lu (行索引8-11)
            # I14-I17: 实验系列2 from Lu (行索引12-15)
            
            # 温度区间标签
            temp_ranges = ['20-90', '90-290', '290-500', '500-550']
            
            # 提取数据
            series_data = {}
            
            # 实验系列1 from Yi (行0-3)
            series_data['Series 1 from Yi'] = {
                'moles': [df.iloc[i]['n（mol）'] for i in range(4)],
                'errors': [df.iloc[i]['Δn（%）'] for i in range(4)],
                'temp_ranges': temp_ranges
            }
            
            # 实验系列2 from Yi (行4-7)
            series_data['Series 2 from Yi'] = {
                'moles': [df.iloc[i]['n（mol）'] for i in range(4, 8)],
                'errors': [df.iloc[i]['Δn（%）'] for i in range(4, 8)],
                'temp_ranges': temp_ranges
            }
            
            # 实验系列1 from Lu (行8-11)
            series_data['Series 1 from Lu'] = {
                'moles': [df.iloc[i]['n（mol）'] for i in range(8, 12)],
                'errors': [df.iloc[i]['Δn（%）'] for i in range(8, 12)],
                'temp_ranges': temp_ranges
            }
            
            # 实验系列2 from Lu (行12-15)
            series_data['Series 2 from Lu'] = {
                'moles': [df.iloc[i]['n（mol）'] for i in range(12, 16)],
                'errors': [df.iloc[i]['Δn（%）'] for i in range(12, 16)],
                'temp_ranges': temp_ranges
            }
            
            # 计算每个系列的总和
            for series_name, data in series_data.items():
                # 过滤掉NaN值
                valid_moles = [m for m in data['moles'] if not pd.isna(m)]
                data['total'] = sum(valid_moles) if valid_moles else 0
                
                # 计算总误差（误差传播）
                valid_errors = [data['moles'][i] * data['errors'][i] / 100 
                               for i in range(len(data['moles'])) 
                               if not pd.isna(data['moles'][i]) and not pd.isna(data['errors'][i])]
                data['total_error'] = np.sqrt(sum(e**2 for e in valid_errors)) if valid_errors else 0
            
            self.processed_data = series_data
            
            print(f"✅ 成功处理4个实验系列的数据")
            for series_name, data in series_data.items():
                print(f"   {series_name}: 总计 {data['total']:.6e} mol")
            
            return True
            
        except Exception as e:
            print(f"❌ 读取数据失败：{e}")
            return False
    
class ExcelSpecificRangeSystem_2:
    """专门处理Excel n_calculated_2 sheet特定单元格范围的系统"""
    
    def __init__(self):
        self.excel_file = None
        self.processed_data = []
    
    def read_volume_result_data_2(self):
        """读取Volume_result.xlsx文件n_calculated_2工作表的特定数据"""
        try:
            # 读取n_calculated_2工作表
            df = pd.read_excel('Volume_result.xlsx', sheet_name='n_calculated_2')
            print(f"✅ 成功读取Volume_result.xlsx文件的n_calculated_2工作表")
            print(f"   📊 数据维度：{df.shape}")
            
            # 提取四个实验系列的数据
            # 根据您的描述：
            # L2-L5: 实验系列1 from Yi (行索引0-3)
            # L6-L9: 实验系列2 from Yi (行索引4-7) 
            # L10-L13: 实验系列1 from Lu (行索引8-11)
            # L14-L17: 实验系列2 from Lu (行索引12-15)
            
            # 温度区间标签
            temp_ranges = ['20-90', '90-290', '290-500', '500-550']
            
            # 提取数据
            series_data = {}
            
            # 实验系列1 from Yi (行0-3)
            series_data['Series 1 from Yi'] = {
                'moles': [df.iloc[i]['n（mol）'] for i in range(4)],
                'errors': [df.iloc[i]['Δn（%）'] for i in range(4)],
                'temp_ranges': temp_ranges
            }
            
            # 实验系列2 from Yi (行4-7)
            series_data['Series 2 from Yi'] = {
                'moles': [df.iloc[i]['n（mol）'] for i in range(4, 8)],
                'errors': [df.iloc[i]['Δn（%）'] for i in range(4, 8)],
                'temp_ranges': temp_ranges
            }
            
            # 实验系列1 from Lu (行8-11)
            series_data['Series 1 from Lu'] = {
                'moles': [df.iloc[i]['n（mol）'] for i in range(8, 12)],
                'errors': [df.iloc[i]['Δn（%）'] for i in range(8, 12)],
                'temp_ranges': temp_ranges
            }
            
            # 实验系列2 from Lu (行12-15)
            series_data['Series 2 from Lu'] = {
                'moles': [df.iloc[i]['n（mol）'] for i in range(12, 16)],
                'errors': [df.iloc[i]['Δn（%）'] for i in range(12, 16)],
                'temp_ranges': temp_ranges
            }
            
            # 计算每个系列的总和
            for series_name, data in series_data.items():
                # 过滤掉NaN值
                valid_moles = [m for m in data['moles'] if not pd.isna(m)]
                data['total'] = sum(valid_moles) if valid_moles else 0
                
                # 计算总误差（误差传播）
                valid_errors = [data['moles'][i] * data['errors'][i] / 100 
                               for i in range(len(data['moles'])) 
                               if not pd.isna(data['moles'][i]) and not pd.isna(data['errors'][i])]
                data['total_error'] = np.sqrt(sum(e**2 for e in valid_errors)) if valid_errors else 0
            
            self.processed_data = series_data
            
            print(f"✅ 成功处理4个实验系列的数据")
            for series_name, data in series_data.items():
                print(f"   {series_name}: 总计 {data['total']:.6e} mol")
            
            return True
            
        except Exception as e:
            print(f"❌ 读取数据失败：{e}")
            return False
    
    def plot_four_series_comparison_2(self):
        """绘制四个实验系列的对比图表（n_calculated_2版本）"""
        if not self.processed_data:
            print("❌ 没有数据可以绘制")
            return False
        
        print("\n🎨 正在生成四个实验系列的对比图表（n_calculated_2版本）...")
        
        # X轴标签：四个温度区间 + 总计
        x_labels = ['20-90', '90-290', '290-500', '500-550', 'Sum']
        x_positions = np.arange(len(x_labels))
        
        # 创建图形 (Nature期刊标准)
        plt.figure(figsize=(8, 6))
        
        # 颜色和样式设置
        colors = ['#000000', '#E31A1C', '#1F78B4', '#33A02C']
        line_styles = ['-', '--', '-.', ':']
        markers = ['o', 's', '^', 'd']
        
        # 为每个实验系列绘制折线
        for i, (series_name, data) in enumerate(self.processed_data.items()):
            # 准备Y值数据（4个温度区间 + 总计）
            y_values = data['moles'].copy()
            y_values.append(data['total'])
            
            # 准备误差值（转换百分比误差为绝对误差）
            error_values = []
            for j in range(len(data['moles'])):
                if pd.isna(data['moles'][j]) or pd.isna(data['errors'][j]):
                    error_values.append(0)
                else:
                    error_values.append(data['moles'][j] * data['errors'][j] / 100)
            error_values.append(data['total_error'])
            
            # 处理NaN值，将其替换为0
            y_values = [0 if pd.isna(val) else val for val in y_values]
            
            # 绘制带误差棒的折线图
            plt.errorbar(x_positions, y_values,
                        yerr=error_values,
                        label=series_name,
                        color=colors[i],
                        linestyle=line_styles[i],
                        linewidth=1.2,
                        marker=markers[i],
                        markersize=6,
                        capsize=4,
                        capthick=1.0,
                        elinewidth=1.0,
                        alpha=0.9,
                        markerfacecolor=colors[i],
                        markeredgecolor='white',
                        markeredgewidth=0.8)
        
        # 设置图表属性
        plt.title('Comparison of Water Vapor Concentration with Error Bars', 
                  fontsize=14, fontweight='bold', pad=20)
        plt.xlabel('Experimental Conditions and Total', fontsize=12, fontweight='bold')
        plt.ylabel('Molar Amount (mol)', fontsize=12, fontweight='bold')
        
        # 设置X轴
        plt.xticks(x_positions, x_labels, fontsize=11, rotation=0)
        plt.yticks(fontsize=11)
        
        # 添加垂直分隔线，分开条件和总计
        plt.axvline(x=3.5, color='gray', linestyle='--', alpha=0.6, linewidth=1.0)
        plt.text(3.5, plt.ylim()[1]*0.9, 'Individual | Total', 
                ha='center', fontsize=9, style='italic', alpha=0.8)
        
        # 设置科学计数法
        plt.ticklabel_format(style='scientific', axis='y', scilimits=(0,0))
        
        # 添加网格
        plt.grid(True, alpha=0.3, linestyle='-', linewidth=0.5)
        
        # 添加图例
        legend = plt.legend(loc='upper left', fontsize=10, 
                          title='Data Files', title_fontsize=11,
                          frameon=True, fancybox=False, shadow=False, 
                          framealpha=0.95, facecolor='white', edgecolor='black')
        legend.get_frame().set_linewidth(0.8)
        
        # 调整布局
        plt.tight_layout(pad=1.0)
        
        # 保存图表
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'four_series_comparison_n_calculated_2_{timestamp}.png'
        
        plt.savefig(filename, dpi=300, bbox_inches='tight', 
                   facecolor='white', edgecolor='none',
                   pad_inches=0.02)
        
        print(f"✅ 四系列对比图表（n_calculated_2版本）已保存为：{filename}")
        print(f"   📐 尺寸: 8×6英寸")
        print(f"   🎨 分辨率: 300 DPI")
        
        # 显示统计信息
        print(f"\n📊 统计信息：")
        for series_name, data in self.processed_data.items():
            print(f"   {series_name}: {data['total']:.6e} mol (±{data['total_error']:.6e})")
        
        # 显示图表
        plt.show()
        
        return True
    
    def run_system_2(self):
        """运行特定Excel范围数据处理系统（n_calculated_2版本）"""
        print("🚀 Excel特定范围数据处理系统（n_calculated_2版本）")
        print("=" * 50)
        print("💡 此功能专门处理Volume_result.xlsx文件中n_calculated_2工作表的L2-L17单元格数据")
        
        # 步骤1：读取Volume_result.xlsx数据
        if not self.read_volume_result_data_2():
            return False
        
        # 步骤2：绘制四个系列的对比图表
        if not self.plot_four_series_comparison_2():
            return False
        
        print("\n🎉 Excel特定范围数据处理系统（n_calculated_2版本）运行完成！")
        return True

    def run_two_group_charts(self):
        """根据用户需求：从 n_calculated_2 绘制两张图（四阶段+Sum）。"""
        try:
            print("🚀 n_calculated_2 两组分图（Current vs Previous）")
            print("=" * 50)
            print("💡 读取 n_calculated_2 的 L 列 (n(mol)) 与 M 列 (Δn(%))\n   图1：Current work（两条折线：实验系列一 L2-L5、实验系列二 L6-L9；附加Sum）\n   图2：Previous work（Lu, 2024–2025 Feb）（两条折线：实验系列一 L10-L13、实验系列二 L14-L17；附加Sum）")

            # 读取数据
            df = pd.read_excel('Volume_result.xlsx', sheet_name='n_calculated_2')
            if 'n（mol）' not in df.columns or 'Δn（%）' not in df.columns:
                print("❌ 未找到必要列：'n（mol）' 或 'Δn（%）'")
                return False

            def safe_series(values):
                return [0 if pd.isna(v) else float(v) for v in values]

            def build_series(rows_slice):
                """从 df 的行切片构建 y(四点)、绝对误差(四点)、百分比(四点)，并追加 Sum 点及其合成误差与等效百分比。"""
                y = safe_series(df.iloc[rows_slice]['n（mol）'].tolist())
                pct = safe_series(df.iloc[rows_slice]['Δn（%）'].tolist())
                yerr_abs = [val * (p/100) for val, p in zip(y, pct)]
                y_sum = sum(y)
                err_sum_abs = float(np.sqrt(sum(e**2 for e in yerr_abs)))
                pct_sum = (err_sum_abs / y_sum * 100) if y_sum != 0 else 0.0
                return y + [y_sum], yerr_abs + [err_sum_abs], pct + [pct_sum]

            # 通用X轴：四阶段(°C) + Sum
            x_labels = ['20–90°C', '90–290°C', '290–500°C', '500–550°C', 'Sum']
            x_positions = np.arange(len(x_labels))

            # 图1：Current work（两条折线：实验系列一、实验系列二）
            cur_y1, cur_e1, cur_p1 = build_series(slice(0, 4))   # L2-L5
            cur_y2, cur_e2, cur_p2 = build_series(slice(4, 8))   # L6-L9

            plt.figure(figsize=(6.81, 4.0))
            plt.title('Previous work (2024–2025 Feb)', fontsize=11, fontweight='bold', pad=12)
            plt.errorbar(x_positions, cur_y1,
                        yerr=cur_e1,
                        label='Series 1',
                        color='#1f77b4',
                        linestyle='--',
                        linewidth=1.0,
                        marker='o',
                        markersize=4,
                        capsize=3,
                        capthick=0.8,
                        elinewidth=0.8,
                        alpha=0.9,
                        markerfacecolor='#1f77b4',
                        markeredgecolor='white',
                        markeredgewidth=0.5)
            plt.errorbar(x_positions, cur_y2,
                        yerr=cur_e2,
                        label='Series 2',
                        color='#ff7f0e',
                        linestyle='--',
                        linewidth=1.0,
                        marker='s',
                        markersize=4,
                        capsize=3,
                        capthick=0.8,
                        elinewidth=0.8,
                        alpha=0.9,
                        markerfacecolor='#ff7f0e',
                        markeredgecolor='white',
                        markeredgewidth=0.5)
            plt.xticks(x_positions, x_labels, fontsize=8, rotation=0)
            plt.yticks(fontsize=8)
            plt.ylabel('Molar Amount (mol)', fontsize=10, fontweight='normal')
            plt.ticklabel_format(style='scientific', axis='y', scilimits=(0,0))
            plt.grid(True, alpha=0.2, linestyle='-', linewidth=0.3)
            plt.legend(loc='upper left', fontsize=8, frameon=True, framealpha=0.95,
                       facecolor='white', edgecolor='black')
            plt.tight_layout(pad=0.8)
            ts = datetime.now().strftime('%Y%m%d_%H%M%S')
            fname1 = f'n_calculated_2_current_work_{ts}.png'
            plt.savefig(fname1, dpi=600, bbox_inches='tight', facecolor='white', edgecolor='none', pad_inches=0.02)
            print(f"✅ 已保存图表（Current work）：{fname1}")

            # 终端打印数据点（图1）
            print("\n📊 数据点（Current work）：")
            def print_series_points(series_label, y_vals, e_vals, p_vals):
                print(f"  {series_label}:")
                for xi, label in enumerate(x_labels):
                    yv = y_vals[xi]
                    ev = e_vals[xi]
                    pv = p_vals[xi]
                    print(f"    X={label}, Y={yv:.6e}, err=±{ev:.6e} ({pv:.2f}%)")
            print_series_points('Series 1', cur_y1, cur_e1, cur_p1)
            print_series_points('Series 2', cur_y2, cur_e2, cur_p2)
            plt.show()

            # 图2：Previous work（两条折线：实验系列一、实验系列二）
            prev_y1, prev_e1, prev_p1 = build_series(slice(8, 12))   # L10-L13
            prev_y2, prev_e2, prev_p2 = build_series(slice(12, 16))  # L14-L17

            plt.figure(figsize=(6.81, 4.0))
            plt.title('Current work', fontsize=11, fontweight='bold', pad=12)
            plt.errorbar(x_positions, prev_y1,
                        yerr=prev_e1,
                        label='Series 1',
                        color='#2ca02c',
                        linestyle='--',
                        linewidth=1.0,
                        marker='o',
                        markersize=4,
                        capsize=3,
                        capthick=0.8,
                        elinewidth=0.8,
                        alpha=0.9,
                        markerfacecolor='#2ca02c',
                        markeredgecolor='white',
                        markeredgewidth=0.5)
            plt.errorbar(x_positions, prev_y2,
                        yerr=prev_e2,
                        label='Series 2',
                        color='#d62728',
                        linestyle='--',
                        linewidth=1.0,
                        marker='s',
                        markersize=4,
                        capsize=3,
                        capthick=0.8,
                        elinewidth=0.8,
                        alpha=0.9,
                        markerfacecolor='#d62728',
                        markeredgecolor='white',
                        markeredgewidth=0.5)
            plt.xticks(x_positions, x_labels, fontsize=8, rotation=0)
            plt.yticks(fontsize=8)
            plt.ylabel('Molar Amount (mol)', fontsize=10, fontweight='normal')
            plt.ticklabel_format(style='scientific', axis='y', scilimits=(0,0))
            plt.grid(True, alpha=0.2, linestyle='-', linewidth=0.3)
            plt.legend(loc='upper left', fontsize=8, frameon=True, framealpha=0.95,
                       facecolor='white', edgecolor='black')
            plt.tight_layout(pad=0.8)
            ts2 = datetime.now().strftime('%Y%m%d_%H%M%S')
            fname2 = f'n_calculated_2_previous_work_{ts2}.png'
            plt.savefig(fname2, dpi=600, bbox_inches='tight', facecolor='white', edgecolor='none', pad_inches=0.02)
            print(f"✅ 已保存图表（Previous work）：{fname2}")

            # 终端打印数据点（图2）
            print("\n📊 数据点（Previous work）：")
            print_series_points('Series 1', prev_y1, prev_e1, prev_p1)
            print_series_points('Series 2', prev_y2, prev_e2, prev_p2)
            plt.show()

            print("\n🎉 两张图已生成完成！")
            return True
        except Exception as e:
            print(f"❌ 生成两张图失败：{e}")
            return False

    def plot_four_series_comparison(self):
        """绘制四个实验系列的对比图表"""
        if not self.processed_data:
            print("❌ 没有数据可以绘制")
            return False
        
        print("\n🎨 正在生成四个实验系列的对比图表...")
        
        # X轴标签：四个温度区间 + 总计
        x_labels = ['20-90', '90-290', '290-500', '500-550', 'Sum']
        x_positions = np.arange(len(x_labels))
        
        # 创建图形 (Nature期刊标准)
        plt.figure(figsize=(8, 6))
        
        # 颜色和样式设置
        colors = ['#000000', '#E31A1C', '#1F78B4', '#33A02C']
        line_styles = ['-', '--', '-.', ':']
        markers = ['o', 's', '^', 'd']
        
        # 为每个实验系列绘制折线
        for i, (series_name, data) in enumerate(self.processed_data.items()):
            # 准备Y值数据（4个温度区间 + 总计）
            y_values = data['moles'].copy()
            y_values.append(data['total'])
            
            # 准备误差值（转换百分比误差为绝对误差）
            error_values = []
            for j in range(len(data['moles'])):
                if pd.isna(data['moles'][j]) or pd.isna(data['errors'][j]):
                    error_values.append(0)
                else:
                    error_values.append(data['moles'][j] * data['errors'][j] / 100)
            error_values.append(data['total_error'])
            
            # 处理NaN值，将其替换为0
            y_values = [0 if pd.isna(val) else val for val in y_values]
            
            # 绘制带误差棒的折线图
            plt.errorbar(x_positions, y_values,
                        yerr=error_values,
                        label=series_name,
                        color=colors[i],
                        linestyle=line_styles[i],
                        linewidth=1.2,
                        marker=markers[i],
                        markersize=6,
                        capsize=4,
                        capthick=1.0,
                        elinewidth=1.0,
                        alpha=0.9,
                        markerfacecolor=colors[i],
                        markeredgecolor='white',
                        markeredgewidth=0.8)
        
        # 设置图表属性
        plt.title('Comparison of Water Vapor Concentration with Error Bars', 
                  fontsize=14, fontweight='bold', pad=20)
        plt.xlabel('Experimental Conditions and Total', fontsize=12, fontweight='bold')
        plt.ylabel('Molar Amount (mol)', fontsize=12, fontweight='bold')
        
        # 设置X轴
        plt.xticks(x_positions, x_labels, fontsize=11, rotation=0)
        plt.yticks(fontsize=11)
        
        # 添加垂直分隔线，分开条件和总计
        plt.axvline(x=3.5, color='gray', linestyle='--', alpha=0.6, linewidth=1.0)
        plt.text(3.5, plt.ylim()[1]*0.9, 'Individual | Total', 
                ha='center', fontsize=9, style='italic', alpha=0.8)
        
        # 设置科学计数法
        plt.ticklabel_format(style='scientific', axis='y', scilimits=(0,0))
        
        # 添加网格
        plt.grid(True, alpha=0.3, linestyle='-', linewidth=0.5)
        
        # 添加图例
        legend = plt.legend(loc='upper left', fontsize=10, 
                          title='Data Files', title_fontsize=11,
                          frameon=True, fancybox=False, shadow=False, 
                          framealpha=0.95, facecolor='white', edgecolor='black')
        legend.get_frame().set_linewidth(0.8)
        
        # 调整布局
        plt.tight_layout(pad=1.0)
        
        # 保存图表
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'four_series_comparison_{timestamp}.png'
        
        plt.savefig(filename, dpi=300, bbox_inches='tight', 
                   facecolor='white', edgecolor='none',
                   pad_inches=0.02)
        
        print(f"✅ 四系列对比图表已保存为：{filename}")
        print(f"   📐 尺寸: 8×6英寸")
        print(f"   🎨 分辨率: 300 DPI")
        
        # 显示统计信息
        print(f"\n📊 统计信息：")
        for series_name, data in self.processed_data.items():
            print(f"   {series_name}: {data['total']:.6e} mol (±{data['total_error']:.6e})")
        
        # 显示图表
        plt.show()
        
        return True
    
    def run_system(self):
        """运行特定Excel范围数据处理系统"""
        print("🚀 Excel特定范围数据处理系统")
        print("=" * 50)
        print("💡 此功能专门处理Volume_result.xlsx文件中的I2-I17单元格数据")
        
        # 步骤1：读取Volume_result.xlsx数据
        if not self.read_volume_result_data():
            return False
        
        # 步骤2：绘制四个系列的对比图表
        if not self.plot_four_series_comparison():
            return False
        
        print("\n🎉 Excel特定范围数据处理系统运行完成！")
        return True

class ExcelDirectImportSystem:
    """直接从Excel导入摩尔数和误差数据的系统 - 原始版本"""
    
    def __init__(self):
        self.data_files = []
        self.processed_data = []
        
    def select_excel_files(self):
        """选择Excel文件"""
        print("\n=== Excel数据文件选择 ===")
        print("支持的文件格式：Excel (.xlsx, .xls)")
        
        if TKINTER_AVAILABLE:
            choice = input("选择文件方式：\n1. 使用图形界面选择\n2. 手动输入文件路径\n请选择 (1/2): ").strip()
            
            if choice == '1':
                return self.select_excel_files_gui()
            elif choice == '2':
                return self.select_excel_files_manual()
            else:
                print("无效选择")
                return False
        else:
            print("🔧 tkinter未安装，将使用手动输入模式")
            return self.select_excel_files_manual()
    
    def select_excel_files_gui(self):
        """使用GUI选择Excel文件"""
        if not TKINTER_AVAILABLE:
            print("❌ tkinter不可用，请使用手动输入模式")
            return self.select_excel_files_manual()
            
        try:
            root = tk.Tk()
            root.withdraw()  # 隐藏主窗口
            
            # 选择多个Excel文件
            file_paths = filedialog.askopenfilenames(
                title="选择Excel数据文件",
                filetypes=[
                    ("Excel files", "*.xlsx *.xls"),
                    ("All files", "*.*")
                ]
            )
            
            root.destroy()
            
            if file_paths:
                self.data_files = list(file_paths)
                print(f"✅ 已选择 {len(self.data_files)} 个文件：")
                for i, file_path in enumerate(self.data_files, 1):
                    filename = os.path.basename(file_path)
                    print(f"   {i}. {filename}")
                return True
            else:
                print("❌ 未选择任何文件")
                return False
                
        except Exception as e:
            print(f"❌ 文件选择失败：{e}")
            print("🔄 切换到手动输入模式...")
            return self.select_excel_files_manual()
    
    def select_excel_files_manual(self):
        """手动选择Excel文件"""
        print("\n=== 手动选择Excel文件 ===")
        
        # 扫描当前目录中的Excel文件
        excel_files = []
        for file in os.listdir('.'):
            if file.lower().endswith(('.xlsx', '.xls')):
                excel_files.append(file)
        
        if not excel_files:
            print("❌ 当前目录中没有找到任何Excel文件")
            return False
        
        print(f"📂 找到 {len(excel_files)} 个Excel文件：")
        for i, file in enumerate(excel_files, 1):
            print(f"{i}. {file}")
        
        print("\n💡 选择方式：")
        print("   • 单个文件：输入编号，如 '1'")
        print("   • 多个文件：用逗号分隔，如 '1,2,3'")
        print("   • 全部文件：输入 'all'")
        
        while True:
            choice = input(f"\n请选择文件 (1-{len(excel_files)}): ").strip().lower()
            
            if choice == 'all':
                selected_files = excel_files
                break
            
            try:
                if ',' in choice:
                    indices = [int(x.strip()) for x in choice.split(',')]
                else:
                    indices = [int(choice)]
                
                selected_files = []
                for idx in indices:
                    if 1 <= idx <= len(excel_files):
                        selected_files.append(excel_files[idx-1])
                    else:
                        print(f"❌ 索引 {idx} 超出范围")
                        continue
                
                if selected_files:
                    break
                else:
                    print("❌ 未选择有效文件")
                    continue
                    
            except ValueError:
                print("❌ 输入格式错误，请重试")
                continue
        
        self.data_files = selected_files
        print(f"✅ 已选择 {len(self.data_files)} 个文件：")
        for i, file in enumerate(self.data_files, 1):
            print(f"   {i}. {file}")
        
        return True
    
    def select_worksheet(self, sheet_names, filename):
        """选择要读取的工作表"""
        if len(sheet_names) == 1:
            print(f"   📄 只有一个工作表：{sheet_names[0]}")
            return sheet_names[0]
        
        print(f"   📊 文件 {filename} 包含多个工作表：")
        for i, sheet in enumerate(sheet_names, 1):
            print(f"      {i}. {sheet}")
        
        # 智能选择：优先选择包含 'n_calculated' 的工作表
        for sheet in sheet_names:
            if 'n_calculated' in sheet.lower():
                print(f"   🎯 自动选择包含 'n_calculated' 的工作表：{sheet}")
                return sheet
        
        # 如果没有找到 n_calculated，让用户选择
        print(f"   💡 未找到 'n_calculated' 工作表，请手动选择：")
        
        while True:
            try:
                choice = input(f"   请选择工作表 (1-{len(sheet_names)}): ").strip()
                choice_num = int(choice)
                if 1 <= choice_num <= len(sheet_names):
                    selected_sheet = sheet_names[choice_num - 1]
                    print(f"   ✅ 已选择工作表：{selected_sheet}")
                    return selected_sheet
                else:
                    print(f"   ❌ 请输入 1-{len(sheet_names)} 之间的数字")
            except ValueError:
                print("   ❌ 请输入有效的数字")
            except KeyboardInterrupt:
                print(f"\n   ❌ 用户取消选择")
                return None
    
    def read_excel_data(self):
        """读取Excel数据"""
        if not self.data_files:
            print("❌ 没有选择文件")
            return False
        
        print(f"\n=== 读取 {len(self.data_files)} 个Excel文件 ===")
        
        self.processed_data = []
        
        for i, file_path in enumerate(self.data_files):
            filename = os.path.basename(file_path)
            print(f"\n📂 正在读取文件 {i+1}/{len(self.data_files)}: {filename}")
            
            try:
                # 读取Excel文件并检查工作表
                excel_file = pd.ExcelFile(file_path)
                sheet_names = excel_file.sheet_names
                print(f"   📋 工作表列表：{sheet_names}")
                
                # 选择工作表
                selected_sheet = self.select_worksheet(sheet_names, filename)
                if not selected_sheet:
                    print(f"   ❌ 未选择工作表，跳过文件")
                    continue
                
                # 读取选定的工作表
                df = pd.read_excel(file_path, sheet_name=selected_sheet)
                print(f"   📊 工作表 '{selected_sheet}' 数据维度：{df.shape[0]} 行 × {df.shape[1]} 列")
                print(f"   📋 列名：{list(df.columns)}")
                
                # 验证并处理数据
                if self.validate_excel_structure(df, filename):
                    processed_df = self.process_excel_data(df, filename)
                    
                    self.processed_data.append({
                        'filename': filename,
                        'filepath': file_path,
                        'data': processed_df,
                        'original_data': df
                    })
                    
                    print(f"   ✅ 文件处理成功")
                else:
                    print(f"   ❌ 文件格式不符合要求，跳过")
                    
            except Exception as e:
                print(f"   ❌ 读取文件失败：{e}")
                continue
        
        if self.processed_data:
            print(f"\n✅ 成功处理 {len(self.processed_data)} 个文件")
            return True
        else:
            print("\n❌ 没有成功处理任何文件")
            return False
    
    def validate_excel_structure(self, df, filename):
        """验证Excel数据结构"""
        print(f"   🔍 验证文件结构...")
        
        # 查找包含温度条件的列
        condition_col = None
        moles_col = None
        error_col = None
        
        # 智能匹配列名
        for col in df.columns:
            col_str = str(col).lower()
            if any(keyword in col_str for keyword in ['variable', '条件', 'condition', 'temp']):
                condition_col = col
            elif any(keyword in col_str for keyword in ['n (mol)', 'moles', 'mol', 'n_mol']):
                moles_col = col
            elif any(keyword in col_str for keyword in ['δn (%)', 'delta', 'error', '%', 'δn']):
                error_col = col
        
        if condition_col is None:
            print(f"   ❌ 未找到条件列（应包含温度范围信息）")
            return False
        
        if moles_col is None:
            print(f"   ❌ 未找到摩尔数列（应为 'n (mol)' 或类似格式）")
            return False
            
        if error_col is None:
            print(f"   ❌ 未找到误差列（应为 'δn (%)' 或类似格式）")
            return False
        
        print(f"   ✅ 找到必要的列：")
        print(f"     条件列: {condition_col}")
        print(f"     摩尔数列: {moles_col}")
        print(f"     误差列: {error_col}")
        
        return True
    
    def process_excel_data(self, df, filename):
        """处理Excel数据"""
        processed_data = []
        
        # 智能匹配列名
        condition_col = None
        moles_col = None
        error_col = None
        
        for col in df.columns:
            col_str = str(col).lower()
            if any(keyword in col_str for keyword in ['variable', '条件', 'condition', 'temp']):
                condition_col = col
            elif any(keyword in col_str for keyword in ['n (mol)', 'moles', 'mol', 'n_mol']):
                moles_col = col
            elif any(keyword in col_str for keyword in ['δn (%)', 'delta', 'error', '%', 'δn']):
                error_col = col
        
        print(f"   📊 处理数据行...")
        
        for index, row in df.iterrows():
            try:
                condition = str(row[condition_col]).strip()
                
                # 跳过非温度条件的行
                if not any(temp_word in condition for temp_word in ['°C', '20-90', '90-290', '290-500', '500-550']):
                    continue
                
                # 读取摩尔数和误差
                moles_value = float(row[moles_col])
                error_percent = float(row[error_col])
                
                # 计算实际误差值
                error_value = moles_value * (error_percent / 100)
                
                processed_data.append({
                    'condition': condition,
                    'moles': moles_value,
                    'error_percent': error_percent,
                    'error_value': error_value,
                    'filename': filename
                })
                
                print(f"     ✓ {condition}: {moles_value:.6e} mol (±{error_percent:.2f}%)")
                
            except (ValueError, KeyError) as e:
                print(f"     ⚠️ 第 {index+1} 行数据处理失败：{e}")
                continue
        
        return processed_data
    
    def plot_excel_comparison(self):
        """绘制Excel数据对比图"""
        if not self.processed_data:
            print("❌ 没有处理后的数据可以绘制")
            return False
        
        print("\n🎨 正在生成Excel数据对比图...")
        
        # 收集所有条件和文件数据
        all_conditions = set()
        file_summaries = {}
        
        for data_entry in self.processed_data:
            filename = data_entry['filename']
            data_list = data_entry['data']
            
            # 收集条件
            conditions = [item['condition'] for item in data_list]
            all_conditions.update(conditions)
            
            # 计算该文件的总和
            total_moles = sum(item['moles'] for item in data_list)
            # 误差传播：总误差 = sqrt(Σ(单个误差^2))
            total_error = np.sqrt(sum(item['error_value']**2 for item in data_list))
            
            file_summaries[filename] = {
                'data': data_list,
                'total_moles': total_moles,
                'total_error': total_error,
                'conditions': conditions
            }
        
        # 按温度排序条件
        def extract_start_temperature(condition_str):
            import re
            match = re.search(r'(\d+)', str(condition_str))
            if match:
                return int(match.group(1))
            return 0
        
        all_conditions_list = sorted(list(all_conditions), key=extract_start_temperature)
        x_labels = all_conditions_list + ['Sum']
        x_positions = np.arange(len(x_labels))
        
        # 创建图形
        plt.figure(figsize=(6.81, 5.0))
        
        # 颜色和样式
        colors = ['#000000', '#E31A1C', '#1F78B4', '#33A02C', '#FF7F00', 
                 '#6A3D9A', '#B15928', '#A6CEE3', '#FDBF6F', '#CAB2D6']
        line_styles = ['-', '--', '-.', ':', '-']
        marker = 'o'
        
        # 为每个文件绘制折线
        for i, data_entry in enumerate(self.processed_data):
            filename = data_entry['filename']
            summary = file_summaries[filename]
            
            # 准备数据
            y_values = []
            error_values = []
            
            # 添加各条件的数据
            for condition in all_conditions_list:
                data_items = [item for item in summary['data'] if item['condition'] == condition]
                if data_items:
                    y_values.append(data_items[0]['moles'])
                    error_values.append(data_items[0]['error_value'])
                else:
                    y_values.append(0)
                    error_values.append(0)
            
            # 添加Sum数据
            y_values.append(summary['total_moles'])
            error_values.append(summary['total_error'])
            
            # 绘制带误差棒的折线图
            color = colors[i % len(colors)]
            line_style = line_styles[i % len(line_styles)]
            
            plt.errorbar(x_positions, y_values, 
                        yerr=error_values,
                        label=filename.replace('.xlsx', '').replace('.xls', ''),
                        color=color, 
                        linestyle=line_style,
                        linewidth=1.0,
                        marker=marker,
                        markersize=4,
                        capsize=3,
                        capthick=0.8,
                        elinewidth=0.8,
                        alpha=0.9,
                        markerfacecolor=color,
                        markeredgecolor='white',
                        markeredgewidth=0.5)
        
        # 设置图表属性
        plt.title('Comparison of Water Vapor Concentration with Error Bars', 
                  fontsize=11, fontweight='bold', pad=15)
        plt.xlabel('Experimental Conditions and Total', fontsize=10, fontweight='normal')
        plt.ylabel('Molar Amount (mol)', fontsize=10, fontweight='normal')
        
        # 设置X轴
        plt.xticks(x_positions, x_labels, rotation=45, ha='right', fontsize=8)
        plt.yticks(fontsize=8)
        
        # 添加垂直分隔线
        if len(all_conditions_list) > 0:
            plt.axvline(x=len(all_conditions_list)-0.5, color='gray', 
                       linestyle='--', alpha=0.6, linewidth=0.8)
            plt.text(len(all_conditions_list)-0.5, plt.ylim()[1]*0.9, 'Individual | Total', 
                    ha='center', fontsize=7, style='italic', alpha=0.8)
        
        # 设置科学计数法
        plt.ticklabel_format(style='scientific', axis='y', scilimits=(0,0))
        
        # 添加网格
        plt.grid(True, alpha=0.2, linestyle='-', linewidth=0.3)
        
        # 添加图例
        legend = plt.legend(loc='upper left', fontsize=8, 
                          title='Data Files', title_fontsize=9,
                          frameon=True, fancybox=False, shadow=False, 
                          framealpha=0.95, facecolor='white', edgecolor='black')
        legend.get_frame().set_linewidth(0.5)
        
        # 调整布局
        plt.tight_layout(pad=0.8)
        
        # 保存图表
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'excel_direct_import_comparison_{timestamp}.png'
        
        plt.savefig(filename, dpi=600, bbox_inches='tight', 
                   facecolor='white', edgecolor='none',
                   pad_inches=0.02)
        
        print(f"✅ Excel直接导入对比图已保存为：{filename}")
        print(f"   📐 尺寸: 6.81×5.0英寸 (Nature双栏标准)")
        print(f"   🎨 分辨率: 600 DPI (期刊发表标准)")
        
        # 显示统计信息
        print(f"\n📊 统计信息：")
        for filename, summary in file_summaries.items():
            print(f"   {filename}: {summary['total_moles']:.6e} mol (±{summary['total_error']:.6e})")
        
        # 显示图表
        plt.show()
        
        return True
    
    def run_system(self):
        """运行Excel直接导入系统"""
        print("🚀 Excel直接导入摩尔数据对比系统")
        print("=" * 50)
        print("💡 此功能支持直接从Excel读取摩尔数值和误差百分比")
        print("   预期Excel格式：包含条件、摩尔数(mol)、误差(%)等列")
        
        # 步骤1：选择Excel文件
        if not self.select_excel_files():
            return False
        
        # 步骤2：读取Excel数据
        if not self.read_excel_data():
            return False
        
        # 步骤3：绘制对比图表
        if not self.plot_excel_comparison():
            return False
        
        print("\n🎉 Excel直接导入系统运行完成！")
        return True

class SumActivationPlotSystem:
    """专门处理Excel sum工作表数据并绘制activation图表的系统"""
    
    def __init__(self):
        self.processed_data = []
    
    def read_sum_data(self):
        """读取Volume_result.xlsx文件sum工作表的数据"""
        try:
            # 读取sum工作表
            df = pd.read_excel('Volume_result.xlsx', sheet_name='sum')
            print(f"✅ 成功读取Volume_result.xlsx文件的sum工作表")
            print(f"   📊 数据维度：{df.shape}")
            
            # 解析特殊格式的数据
            # 第一个数据点在列名中
            first_series = str(df.columns[0]).strip()
            first_value = float(df.columns[1])
            
            # 构建数据列表
            data_points = [(first_series, first_value)]
            
            # 其余数据在DataFrame的行中
            for index, row in df.iterrows():
                series_name = str(row.iloc[0]).strip()
                value = float(row.iloc[1])
                data_points.append((series_name, value))
            
            print(f"✅ 成功解析数据点:")
            for series, value in data_points:
                print(f"   {series}: {value:.6e} mol")
            
            self.processed_data = data_points
            return True
            
        except Exception as e:
            print(f"❌ 读取数据失败：{e}")
            return False
    
    def plot_activation_chart(self):
        """绘制activation点图（Nature格式）"""
        if not self.processed_data:
            print("❌ 没有数据可以绘制")
            return False
        
        print("\n🎨 正在生成activation点图（Nature格式，双刻度 Non-active / Active）...")
        
        # 提取数据
        series_names = [item[0] for item in self.processed_data]
        mol_values = [item[1] for item in self.processed_data]
        
        # 创建图形 (Nature期刊标准)
        plt.figure(figsize=(6.81, 5.0))  # Nature双栏标准宽度
        
        # Nature期刊标准颜色和标记
        point_color = '#4A90E2'  # 专业蓝色
        markers = ['o', 's', '^', 'd']  # 圆形、方形、三角形、菱形
        
        # 将 Yi -> Current Experiment, Lu -> Previous Experiment
        def transform_name(name: str) -> str:
            safe = str(name)
            # 兼容大小写/拼写
            safe = safe.replace('Yi', 'Current Experiment').replace('yi', 'Current Experiment')
            safe = safe.replace('Lu', 'Previous Experiment').replace('lu', 'Previous Experiment')
            safe = safe.replace('seires', 'series').replace('seies', 'series')
            return safe
        
        # 创建点图
        # 仅两个x坐标：0 -> Non-active，1 -> Active
        # 规则：前两个点放在 Non-active，后两个点放在 Active（若不足四个，尽量按顺序分配）
        x_positions = [0 if i < 2 else 1 for i in range(len(series_names))]
        
        for i, (x, y, name) in enumerate(zip(x_positions, mol_values, series_names)):
            marker = markers[i % len(markers)]
            label_name = transform_name(name)
            plt.scatter(x, y, color=point_color, s=100, 
                       marker=marker, alpha=0.8, 
                       edgecolors='black', linewidth=1.0,
                       label=label_name)
        
        # 设置图表属性 (Nature期刊标准)
        plt.xlabel('Activation', fontsize=10, fontweight='bold')
        plt.ylabel('mol of Water', fontsize=10, fontweight='bold')
        
        # 仅两个刻度：Non-active 和 Active
        plt.xticks([0, 1], ['Non-active', 'Active'])
        plt.yticks(fontsize=8)
        
        # 设置科学计数法
        plt.ticklabel_format(style='scientific', axis='y', scilimits=(0,0))
        
        # 在每个点旁边显示标注：左侧点标注在右侧，右侧点标注在左侧；为同侧点增加更明显的上下错开
        left_idx = 0
        right_idx = 0
        for i, (x, y, name) in enumerate(zip(x_positions, mol_values, series_names)):
            label_text = f"{transform_name(name)}\n{y:.2e}"
            if x < 0.5:
                # Non-active（左侧）：标注放右边
                dx, ha = 24, 'left'
                dy = -18 if (left_idx % 2 == 0) else 18
                left_idx += 1
            else:
                # Active（右侧）：标注放左边
                dx, ha = -24, 'right'
                dy = -10 if (right_idx % 2 == 0) else 10
                right_idx += 1
            plt.annotate(label_text, (x, y), 
                        xytext=(dx, dy), textcoords='offset points',
                        fontsize=8, fontweight='bold',
                        ha=ha, va='center',
                        bbox=dict(boxstyle='round,pad=0.3', 
                                 facecolor='white', alpha=0.8, 
                                 edgecolor='gray', linewidth=0.5))
        
        # 添加网格 (Nature标准：细网格)
        plt.grid(True, alpha=0.2, linestyle='-', linewidth=0.3, axis='y')
        
        # 添加图例
        plt.legend(loc='upper left', fontsize=8, 
                  title='Data Series', title_fontsize=9,
                  frameon=True, fancybox=False, shadow=False, 
                  framealpha=0.95, facecolor='white', edgecolor='black')
        
        # 调整布局 (Nature标准)
        plt.tight_layout(pad=0.8)
        
        # 保存图表
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'activation_sum_scatter_{timestamp}.png'
        
        # Nature标准：高质量PNG (600 DPI)
        plt.savefig(filename, dpi=600, bbox_inches='tight', 
                   facecolor='white', edgecolor='none',
                   pad_inches=0.02)
        
        print(f"✅ Activation点图已保存为：{filename}")
        print(f"   📐 尺寸: 6.81×5.0英寸 (Nature双栏标准)")
        print(f"   🎨 分辨率: 600 DPI (期刊发表标准)")
        
        # 显示统计信息
        print(f"\n📊 统计信息：")
        for series, value in self.processed_data:
            print(f"   {series}: {value:.6e} mol")
        print(f"   总计: {sum(mol_values):.6e} mol")
        
        # 显示图表
        plt.show()
        
        return True
    
    def run_system(self):
        """运行sum activation图表系统"""
        print("🚀 Sum Activation图表生成系统")
        print("=" * 50)
        print("💡 此功能专门处理Volume_result.xlsx文件中sum工作表的数据")
        
        # 步骤1：读取sum数据
        if not self.read_sum_data():
            return False
        
        # 步骤2：绘制activation图表
        if not self.plot_activation_chart():
            return False
        
        print("\n🎉 Sum Activation图表系统运行完成！")
        return True

class TwoTablesComparisonSystem:
    """对比n_calculated和n_calculated_2两个工作表数据的系统"""
    
    def __init__(self):
        self.table1_data = []  # n_calculated数据
        self.table2_data = []  # n_calculated_2数据
        self.comparison_data = []  # 对比数据
    
    def read_both_tables_data(self):
        """读取两个工作表的数据"""
        try:
            print("🔍 正在读取两个工作表的数据...")
            
            # 读取n_calculated工作表
            df1 = pd.read_excel('Volume_result.xlsx', sheet_name='n_calculated')
            print(f"✅ 成功读取n_calculated工作表，数据维度：{df1.shape}")
            
            # 读取n_calculated_2工作表
            df2 = pd.read_excel('Volume_result.xlsx', sheet_name='n_calculated_2')
            print(f"✅ 成功读取n_calculated_2工作表，数据维度：{df2.shape}")
            
            # 处理n_calculated数据（23行，包含更多系列）
            print("\n📊 处理n_calculated数据...")
            table1_series = {}
            current_person = None
            
            for index, row in df1.iterrows():
                if pd.notna(row['Unnamed: 0']):  # 新的人员开始
                    current_person = str(row['Unnamed: 0']).strip()
                
                if pd.notna(row['Variable']) and pd.notna(row['n（mol）']):
                    variable = str(row['Variable']).strip()
                    moles = float(row['n（mol）'])
                    error_pct = float(row['Δn（%）'])
                    
                    series_key = f"{current_person} {variable}"
                    if series_key not in table1_series:
                        table1_series[series_key] = []
                    
                    table1_series[series_key].append({
                        'moles': moles,
                        'error_pct': error_pct,
                        'variable': variable
                    })
            
            # 计算table1每个系列的总和
            for series_name, data_list in table1_series.items():
                total_moles = sum(item['moles'] for item in data_list)
                # 误差传播
                total_error = np.sqrt(sum((item['moles'] * item['error_pct'] / 100)**2 for item in data_list))
                
                self.table1_data.append({
                    'series_name': series_name,
                    'total_moles': total_moles,
                    'total_error': total_error,
                    'data_points': data_list
                })
            
            print(f"   找到 {len(self.table1_data)} 个系列")
            for series in self.table1_data:
                print(f"     {series['series_name']}: {series['total_moles']:.6e} mol")
            
            # 处理n_calculated_2数据（16行，4个系列）
            print("\n📊 处理n_calculated_2数据...")
            # 温度区间标签
            temp_ranges = ['20-90', '90-290', '290-500', '500-550']
            
            # 提取四个实验系列的数据
            series_data_2 = {}
            
            # 实验系列1 from Yi (行0-3)
            series_data_2['Yi Series 1'] = {
                'moles': [df2.iloc[i]['n（mol）'] for i in range(4)],
                'errors': [df2.iloc[i]['Δn（%）'] for i in range(4)],
                'temp_ranges': temp_ranges
            }
            
            # 实验系列2 from Yi (行4-7)
            series_data_2['Yi Series 2'] = {
                'moles': [df2.iloc[i]['n（mol）'] for i in range(4, 8)],
                'errors': [df2.iloc[i]['Δn（%）'] for i in range(4, 8)],
                'temp_ranges': temp_ranges
            }
            
            # 实验系列1 from Lu (行8-11)
            series_data_2['Lu Series 1'] = {
                'moles': [df2.iloc[i]['n（mol）'] for i in range(8, 12)],
                'errors': [df2.iloc[i]['Δn（%）'] for i in range(8, 12)],
                'temp_ranges': temp_ranges
            }
            
            # 实验系列2 from Lu (行12-15)
            series_data_2['Lu Series 2'] = {
                'moles': [df2.iloc[i]['n（mol）'] for i in range(12, 16)],
                'errors': [df2.iloc[i]['Δn（%）'] for i in range(12, 16)],
                'temp_ranges': temp_ranges
            }
            
            # 计算每个系列的总和
            for series_name, data in series_data_2.items():
                # 过滤掉NaN值
                valid_moles = [m for m in data['moles'] if not pd.isna(m)]
                total_moles = sum(valid_moles) if valid_moles else 0
                
                # 计算总误差（误差传播）
                valid_errors = [data['moles'][i] * data['errors'][i] / 100 
                               for i in range(len(data['moles'])) 
                               if not pd.isna(data['moles'][i]) and not pd.isna(data['errors'][i])]
                total_error = np.sqrt(sum(e**2 for e in valid_errors)) if valid_errors else 0
                
                self.table2_data.append({
                    'series_name': series_name,
                    'total_moles': total_moles,
                    'total_error': total_error,
                    'temp_data': data
                })
            
            print(f"   找到 {len(self.table2_data)} 个系列")
            for series in self.table2_data:
                print(f"     {series['series_name']}: {series['total_moles']:.6e} mol")
            
            return True
            
        except Exception as e:
            print(f"❌ 读取数据失败：{e}")
            return False
    
    def create_comparison_data(self):
        """创建对比数据结构"""
        print("\n🔄 正在创建对比数据...")
        
        # 尝试匹配相似的系列进行对比
        comparison_pairs = []
        
        # 按人员和系列编号尝试匹配
        for t1_series in self.table1_data:
            for t2_series in self.table2_data:
                t1_name = t1_series['series_name'].lower()
                t2_name = t2_series['series_name'].lower()
                
                # 匹配逻辑：包含相同的人员名称和系列编号
                if ('yi' in t1_name and 'yi' in t2_name and 'series 1' in t1_name and 'series 1' in t2_name) or \
                   ('yi' in t1_name and 'yi' in t2_name and 'series 2' in t1_name and 'series 2' in t2_name) or \
                   ('lu' in t1_name and 'lu' in t2_name and 'series 1' in t1_name and 'series 1' in t2_name) or \
                   ('lu' in t1_name and 'lu' in t2_name and 'series 2' in t1_name and 'series 2' in t2_name):
                    
                    comparison_pairs.append({
                        'table1_series': t1_series,
                        'table2_series': t2_series,
                        'difference': t1_series['total_moles'] - t2_series['total_moles'],
                        'relative_diff': ((t1_series['total_moles'] - t2_series['total_moles']) / 
                                        t1_series['total_moles'] * 100) if t1_series['total_moles'] != 0 else 0
                    })
        
        # 如果没有找到匹配，创建所有数据的对比
        if not comparison_pairs:
            print("   未找到直接匹配的系列，将显示所有数据进行对比")
            self.comparison_data = {
                'table1_all': self.table1_data,
                'table2_all': self.table2_data,
                'pairs': []
            }
        else:
            print(f"   找到 {len(comparison_pairs)} 对匹配的系列")
            for pair in comparison_pairs:
                print(f"     {pair['table1_series']['series_name']} vs {pair['table2_series']['series_name']}")
                print(f"       差值: {pair['difference']:.6e} mol ({pair['relative_diff']:.2f}%)")
            
            self.comparison_data = {
                'table1_all': self.table1_data,
                'table2_all': self.table2_data,
                'pairs': comparison_pairs
            }
        
        return True
    
    def plot_comparison_chart(self):
        """绘制两个表格的对比折线图"""
        if not self.comparison_data:
            print("❌ 没有对比数据可以绘制")
            return False
        
        print("\n🎨 正在生成两表格对比折线图（Nature格式）...")
        
        # 创建图形 (Nature期刊标准)
        plt.figure(figsize=(10, 6))
        
        # 温度区间标签作为X轴
        temp_ranges = ['20-90', '90-290', '290-500', '500-550', 'Sum']
        x_positions = np.arange(len(temp_ranges))
        
        # 颜色和样式设置 - 为更多线条准备
        colors_t1 = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728']  # n_calculated的颜色
        colors_t2 = ['#9467bd', '#8c564b', '#e377c2', '#7f7f7f']  # n_calculated_2的颜色
        line_styles_t1 = ['-', '--', '-.', ':']  # n_calculated的线型
        line_styles_t2 = ['-', '--', '-.', ':']  # n_calculated_2的线型
        markers_t1 = ['o', 's', '^', 'd']  # n_calculated的标记
        markers_t2 = ['v', 'p', '*', 'h']  # n_calculated_2的标记
        
        # 绘制n_calculated_2的4条线（原有的4条线）
        for i, series in enumerate(self.comparison_data['table2_all']):
            series_name = series['series_name']
            temp_data = series['temp_data']
            
            # 准备Y值数据（4个温度区间 + 总计）
            y_values = temp_data['moles'].copy()
            y_values.append(series['total_moles'])
            
            # 准备误差值（转换百分比误差为绝对误差）
            error_values = []
            for j in range(len(temp_data['moles'])):
                if pd.isna(temp_data['moles'][j]) or pd.isna(temp_data['errors'][j]):
                    error_values.append(0)
                else:
                    error_values.append(temp_data['moles'][j] * temp_data['errors'][j] / 100)
            error_values.append(series['total_error'])
            
            # 处理NaN值，将其替换为0
            y_values = [0 if pd.isna(val) else val for val in y_values]
            
            # 绘制带误差棒的折线图 (n_calculated_2)
            plt.errorbar(x_positions, y_values,
                        yerr=error_values,
                        label=f"{series_name} (Method 2: Temperature Separated Calculation)",
                        color=colors_t2[i],
                        linestyle=line_styles_t2[i],
                        linewidth=1.2,
                        marker=markers_t2[i],
                        markersize=6,
                        capsize=4,
                        capthick=1.0,
                        elinewidth=1.0,
                        alpha=0.9,
                        markerfacecolor=colors_t2[i],
                        markeredgecolor='white',
                        markeredgewidth=0.8)
        
        # 绘制n_calculated的线条（新增的折线）
        # 需要重新组织n_calculated数据为按温度区间的格式
        table1_organized = self.organize_table1_by_temp(self.comparison_data['table1_all'])
        
        for i, (series_name, series_data) in enumerate(table1_organized.items()):
            if i < len(colors_t1):  # 确保不超出颜色数组范围
                # 绘制带误差棒的折线图 (n_calculated)
                plt.errorbar(x_positions, series_data['y_values'],
                            yerr=series_data['error_values'],
                            label=f"{series_name} (Method 1: Overall Temperature Calculation)",
                            color=colors_t1[i],
                            linestyle=line_styles_t1[i],
                            linewidth=1.2,
                            marker=markers_t1[i],
                            markersize=6,
                            capsize=4,
                            capthick=1.0,
                            elinewidth=1.0,
                            alpha=0.9,
                            markerfacecolor=colors_t1[i],
                            markeredgecolor='white',
                            markeredgewidth=0.8)
        
        # 设置图表属性 (Nature期刊标准)
        plt.title('Molar Amount of Water by Different Calculation Methods with Error Bars', 
                  fontsize=14, fontweight='bold', pad=20)
        plt.xlabel('Experimental Conditions and Total', fontsize=12, fontweight='bold')
        plt.ylabel('Molar Amount (mol)', fontsize=12, fontweight='bold')
        
        # 设置X轴
        plt.xticks(x_positions, temp_ranges, fontsize=11, rotation=0)
        plt.yticks(fontsize=10)
        
        # 添加垂直分隔线，分开条件和总计
        plt.axvline(x=3.5, color='gray', linestyle='--', alpha=0.6, linewidth=1.0)
        plt.text(3.5, plt.ylim()[1]*0.9, 'Individual | Total', 
                ha='center', fontsize=9, style='italic', alpha=0.8)
        
        # 设置科学计数法
        plt.ticklabel_format(style='scientific', axis='y', scilimits=(0,0))
        
        # 添加网格 (Nature标准：细网格)
        plt.grid(True, alpha=0.2, linestyle='-', linewidth=0.3, axis='y')
        
        # 添加图例
        plt.legend(loc='upper left', fontsize=8, 
                  title='Data Series', title_fontsize=9,
                  frameon=True, fancybox=False, shadow=False, 
                  framealpha=0.95, facecolor='white', edgecolor='black',
                  ncol=2)  # 使用两列显示图例，因为线条较多
        
        # 调整布局 (Nature标准)
        plt.tight_layout(pad=1.0)
        
        # 保存图表
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'two_tables_lineplot_comparison_{timestamp}.png'
        
        # Nature标准：高质量PNG (600 DPI)
        plt.savefig(filename, dpi=600, bbox_inches='tight', 
                   facecolor='white', edgecolor='none',
                   pad_inches=0.02)
        
        print(f"✅ 两表格对比折线图已保存为：{filename}")
        print(f"   📐 尺寸: 10×6英寸")
        print(f"   🎨 分辨率: 600 DPI (期刊发表标准)")
        print(f"   📊 折线数量: {len(self.comparison_data['table2_all']) + len(table1_organized)} 条")
        
        # 显示对比统计信息
        print(f"\n📊 对比统计信息：")
        print(f"📋 n_calculated表格 ({len(table1_organized)} 个系列):")
        for series_name, data in table1_organized.items():
            print(f"     {series_name}: {data['total']:.6e} mol")
        
        print(f"📋 n_calculated_2表格 ({len(self.comparison_data['table2_all'])} 个系列):")
        for series in self.comparison_data['table2_all']:
            print(f"     {series['series_name']}: {series['total_moles']:.6e} mol")
        
        # 显示图表
        plt.show()
        
        return True
    
    def organize_table1_by_temp(self, table1_data):
        """将table1数据按温度区间重新组织，类似table2的格式"""
        # 按人员和系列分组
        organized = {}
        temp_ranges = ['20-90', '90-290', '290-500', '500-550']
        
        # 按系列分组
        series_groups = {}
        for series in table1_data:
            series_name = series['series_name']
            # 提取人员和系列信息
            if 'Yi' in series_name and 'seires 1' in series_name:
                key = 'Yi Series 1'
            elif 'Yi' in series_name and 'seires 2' in series_name:
                key = 'Yi Series 2'
            elif 'Lu' in series_name and 'seires 1' in series_name:
                key = 'Lu Series 1'
            elif 'Lu' in series_name and 'seires 2' in series_name:
                key = 'Lu Series 2'
            else:
                continue
            
            if key not in series_groups:
                series_groups[key] = []
            series_groups[key].append(series)
        
        # 为每个组创建按温度区间的数据
        for group_name, group_series in series_groups.items():
            y_values = [0] * 5  # 4个温度区间 + 总计
            error_values = [0] * 5
            total_moles = 0
            total_error_squared = 0
            
            # 按温度区间分配数据
            for series in group_series:
                for data_point in series['data_points']:
                    variable = data_point['variable']
                    moles = data_point['moles']
                    error = moles * data_point['error_pct'] / 100
                    
                    # 根据variable确定温度区间索引
                    if '20-90' in variable:
                        idx = 0
                    elif '90-290' in variable:
                        idx = 1
                    elif '290-500' in variable:
                        idx = 2
                    elif '500-550' in variable:
                        idx = 3
                    else:
                        continue
                    
                    y_values[idx] += moles
                    error_values[idx] = np.sqrt(error_values[idx]**2 + error**2)
                    total_moles += moles
                    total_error_squared += error**2
            
            # 设置总计
            y_values[4] = total_moles
            error_values[4] = np.sqrt(total_error_squared)
            
            organized[group_name] = {
                'y_values': y_values,
                'error_values': error_values,
                'total': total_moles
            }
        
        return organized
    
    def run_system(self):
        """运行两表格对比系统"""
        print("🚀 n_calculated vs n_calculated_2 对比系统")
        print("=" * 50)
        print("💡 此功能对比Volume_result.xlsx文件中两个工作表的数据差异")
        
        # 步骤1：读取两个表格的数据
        if not self.read_both_tables_data():
            return False
        
        # 步骤2：创建对比数据
        if not self.create_comparison_data():
            return False
        
        # 步骤3：绘制对比图表
        if not self.plot_comparison_chart():
            return False
        
        print("\n🎉 两表格对比系统运行完成！")
        return True

def main():
    """主函数"""
    print("🧪 水分子计算分析系统")
    print("=" * 40)
    print("请选择功能模式：")
    print("1. 原有的水摩尔数计算器（柱状图）")
    print("2. 🆕 多文件折线图对比系统（带误差棒）")
    print("3. 🆕 Excel直接导入摩尔数据对比系统")
    print("4. 🆕 Excel特定范围数据处理系统（四个实验系列）")
    print("5. 🆕 Excel n_calculated_2工作表数据处理系统")
    print("6. 🆕 Sum Activation图表生成系统")
    print("7. 水摩尔量对比出图（2个图）")
    print("8. 退出")
    
    while True:
        choice = input("\n请选择功能 (1/2/3/4/5/6/7/8): ").strip()
        
        if choice == '1':
            # 原有功能
            calculator = WaterMolCalculator()
            print("\n=== 水摩尔数计算器 ===")
            if calculator.choose_from_all_csv_files():
                # 显示摘要
                calculator.display_summary()
                
                # 保存结果
                calculator.save_results()
                
                # 自动使用自定义模式生成图表
                print("\n🎨 正在生成自定义图表...")
                calculator.plot_results(quick_mode=False)
                
                print("\n✅ 程序执行完成！")
            else:
                print("❌ 程序执行失败，请检查输入数据。")
            break
            
        elif choice == '2':
            # 新的多文件折线图系统
            lineplot_system = MultiFileLineplotSystem()
            lineplot_system.run_system()
            break
            
        elif choice == '3':
            # Excel直接导入系统
            excel_system = ExcelDirectImportSystem()
            excel_system.run_system()
            break
            
        elif choice == '4':
            # 新的Excel特定范围系统
            excel_range_system = ExcelSpecificRangeSystem()
            excel_range_system.run_system()
            break
            
        elif choice == '5':
            # 新的Excel n_calculated_2系统
            excel_range_system_2 = ExcelSpecificRangeSystem_2()
            excel_range_system_2.run_system_2()
            break
            
        elif choice == '6':
            # 新的Sum Activation图表系统
            sum_system = SumActivationPlotSystem()
            sum_system.run_system()
            break
            
        elif choice == '7':
            # 改为：n_calculated_2 两组分图（Current vs Previous）
            excel_range_system_2 = ExcelSpecificRangeSystem_2()
            excel_range_system_2.run_two_group_charts()
            break
            
        elif choice == '8':
            print("👋 感谢使用，再见！")
            break
            
        else:
            print("❌ 无效选择，请输入 1、2、3、4、5、6、7 或 8")

if __name__ == "__main__":
    main() 