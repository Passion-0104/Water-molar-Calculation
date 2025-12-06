import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
from matplotlib import rcParams
import os
import json

# 设置中文字体
rcParams['font.sans-serif'] = ['SimHei', 'Arial Unicode MS', 'DejaVu Sans']
rcParams['axes.unicode_minus'] = False

class ChartEditor:
    def __init__(self):
        self.data = None
        self.settings = {
            'title': 'Molar Amount of Water Vapor',
            'xlabel': 'Sample Groups',
            'ylabel': 'Molar Amount (mol)',
            'color': '#4A90E2',
            'show_values': True,
            'figure_size': (8, 6),
            'title_fontsize': 14,
            'label_fontsize': 12,
            'value_fontsize': 11,
            'filename': 'custom_chart',
            'grid': True,
            'rotation': 0,
            'bar_width': 0.8,
            'alpha': 0.8
        }
        
    def load_data(self, filename=None):
        """加载数据文件"""
        if filename is None:
            # 列出可用的结果文件
            result_files = [f for f in os.listdir('.') if f.endswith('_results.csv') or f == 'water_mol_results.csv']
            
            if not result_files:
                print("未找到结果文件，请先运行计算程序生成数据")
                return False
            
            print("可用的数据文件:")
            for i, file in enumerate(result_files, 1):
                print(f"{i}. {file}")
            
            choice = input("选择数据文件 (输入编号): ").strip()
            try:
                filename = result_files[int(choice) - 1]
            except:
                print("无效选择")
                return False
        
        try:
            self.data = pd.read_csv(filename, encoding='utf-8-sig')
            print(f"成功加载数据文件: {filename}")
            print(f"包含 {len(self.data)} 组数据")
            return True
        except Exception as e:
            print(f"加载数据文件失败: {e}")
            return False
    
    def preview_chart(self):
        """预览图表"""
        if self.data is None:
            print("请先加载数据文件")
            return
        
        self._create_chart(preview=True)
    
    def _create_chart(self, preview=False):
        """创建图表"""
        # 提取数据
        if '条件' in self.data.columns:
            groups = self.data['条件'].tolist()
        else:
            groups = [f'Group {i+1}' for i in range(len(self.data))]
        
        moles = self.data['摩尔数(mol)'].tolist()
        
        # 过滤掉 Total Sum 行（如果存在）
        filtered_data = [(g, m) for g, m in zip(groups, moles) 
                        if g != 'Total Sum' and str(g) != '-']
        
        if len(filtered_data) != len(groups):
            # 如果有 Total Sum，询问是否包含
            include_sum = input("检测到总和数据，是否包含在图表中？(y/n): ").lower().strip()
            if include_sum not in ['y', 'yes', '是', '1']:
                groups, moles = zip(*filtered_data) if filtered_data else ([], [])
                groups, moles = list(groups), list(moles)
        
        if not groups:
            print("没有有效数据可以绘制")
            return
        
        # 创建图形
        plt.figure(figsize=self.settings['figure_size'])
        
        # 绘制柱状图
        bars = plt.bar(groups, moles, 
                      color=self.settings['color'], 
                      alpha=self.settings['alpha'],
                      width=self.settings['bar_width'],
                      edgecolor='black', 
                      linewidth=0.8)
        
        # 设置标题和标签
        plt.title(self.settings['title'], 
                 fontsize=self.settings['title_fontsize'], 
                 fontweight='bold', pad=15)
        plt.xlabel(self.settings['xlabel'], 
                  fontsize=self.settings['label_fontsize'], 
                  fontweight='bold')
        plt.ylabel(self.settings['ylabel'], 
                  fontsize=self.settings['label_fontsize'], 
                  fontweight='bold')
        
        # 设置网格
        if self.settings['grid']:
            plt.grid(axis='y', alpha=0.3, linestyle='-', linewidth=0.5)
        
        # 显示数值标签
        if self.settings['show_values']:
            for bar, mole in zip(bars, moles):
                height = bar.get_height()
                plt.text(bar.get_x() + bar.get_width()/2., height,
                        f'{mole:.2e}', ha='center', va='bottom', 
                        fontsize=self.settings['value_fontsize'], 
                        fontweight='bold')
        
        # 设置X轴标签旋转
        plt.xticks(rotation=self.settings['rotation'], ha='right' if self.settings['rotation'] > 0 else 'center')
        plt.yticks(fontsize=11)
        
        # 设置y轴为科学计数法
        plt.ticklabel_format(style='scientific', axis='y', scilimits=(0,0))
        
        # 调整布局
        plt.tight_layout()
        
        if not preview:
            # 保存图片
            png_filename = f"{self.settings['filename']}.png"
            pdf_filename = f"{self.settings['filename']}.pdf"
            plt.savefig(png_filename, dpi=300, bbox_inches='tight', 
                       facecolor='white', edgecolor='none')
            plt.savefig(pdf_filename, dpi=300, bbox_inches='tight', 
                       facecolor='white', edgecolor='none')
            print(f"图表已保存: {png_filename}, {pdf_filename}")
        else:
            print("图表预览 (关闭窗口继续)")
        
        plt.show()
    
    def edit_settings(self):
        """编辑图表设置"""
        while True:
            print("\n=== 图表设置编辑器 ===")
            print("1. 标题设置")
            print("2. 轴标签设置") 
            print("3. 颜色和样式")
            print("4. 字体大小")
            print("5. 图表尺寸")
            print("6. 高级设置")
            print("7. 预览图表")
            print("8. 保存图表")
            print("9. 保存/加载设置")
            print("0. 返回主菜单")
            
            choice = input("\n请选择 (0-9): ").strip()
            
            if choice == '1':
                self._edit_titles()
            elif choice == '2':
                self._edit_labels()
            elif choice == '3':
                self._edit_colors()
            elif choice == '4':
                self._edit_fonts()
            elif choice == '5':
                self._edit_size()
            elif choice == '6':
                self._edit_advanced()
            elif choice == '7':
                self.preview_chart()
            elif choice == '8':
                self._create_chart()
            elif choice == '9':
                self._settings_menu()
            elif choice == '0':
                break
            else:
                print("无效选择")
    
    def _edit_titles(self):
        """编辑标题"""
        print(f"\n当前标题: {self.settings['title']}")
        new_title = input("新标题 (直接回车保持不变): ").strip()
        if new_title:
            self.settings['title'] = new_title
            print("标题已更新")
    
    def _edit_labels(self):
        """编辑轴标签"""
        print(f"\n当前X轴标签: {self.settings['xlabel']}")
        new_xlabel = input("新X轴标签 (直接回车保持不变): ").strip()
        if new_xlabel:
            self.settings['xlabel'] = new_xlabel
        
        print(f"当前Y轴标签: {self.settings['ylabel']}")
        new_ylabel = input("新Y轴标签 (直接回车保持不变): ").strip()
        if new_ylabel:
            self.settings['ylabel'] = new_ylabel
        
        print("轴标签已更新")
    
    def _edit_colors(self):
        """编辑颜色和样式"""
        print("\n颜色选项:")
        colors = {
            '1': ('#4A90E2', '蓝色'),
            '2': ('#5CB85C', '绿色'),
            '3': ('#F0AD4E', '橙色'),
            '4': ('#D9534F', '红色'),
            '5': ('#9B59B6', '紫色'),
            '6': ('#34495E', '深灰'),
            '7': ('#E67E22', '深橙'),
            '8': ('#2ECC71', '翠绿')
        }
        
        for key, (color, name) in colors.items():
            print(f"{key}. {name} - {color}")
        print("9. 自定义颜色")
        
        choice = input("选择颜色 (1-9): ").strip()
        if choice in colors:
            self.settings['color'] = colors[choice][0]
            print(f"颜色已更新为: {colors[choice][1]}")
        elif choice == '9':
            custom_color = input("输入颜色代码 (如 #FF5733): ").strip()
            if custom_color:
                self.settings['color'] = custom_color
                print("自定义颜色已设置")
        
        # 透明度设置
        try:
            alpha = input(f"透明度 (0.0-1.0) [{self.settings['alpha']}]: ").strip()
            if alpha:
                self.settings['alpha'] = float(alpha)
        except:
            print("透明度输入无效")
        
        # 柱子宽度
        try:
            width = input(f"柱子宽度 (0.1-1.0) [{self.settings['bar_width']}]: ").strip()
            if width:
                self.settings['bar_width'] = float(width)
        except:
            print("宽度输入无效")
    
    def _edit_fonts(self):
        """编辑字体大小"""
        try:
            title_size = input(f"标题字体大小 [{self.settings['title_fontsize']}]: ").strip()
            if title_size:
                self.settings['title_fontsize'] = int(title_size)
            
            label_size = input(f"轴标签字体大小 [{self.settings['label_fontsize']}]: ").strip()
            if label_size:
                self.settings['label_fontsize'] = int(label_size)
            
            value_size = input(f"数值标签字体大小 [{self.settings['value_fontsize']}]: ").strip()
            if value_size:
                self.settings['value_fontsize'] = int(value_size)
            
            print("字体设置已更新")
        except:
            print("字体大小输入无效")
    
    def _edit_size(self):
        """编辑图表尺寸"""
        print("\n尺寸预设:")
        sizes = {
            '1': ((8, 6), '论文标准'),
            '2': ((10, 6), '演示用'),
            '3': ((12, 6), '宽屏'),
            '4': ((8, 8), '正方形'),
            '5': ((10, 8), '大图')
        }
        
        for key, (size, name) in sizes.items():
            print(f"{key}. {name} - {size[0]}×{size[1]}")
        print("6. 自定义尺寸")
        
        choice = input("选择尺寸 (1-6): ").strip()
        if choice in sizes:
            self.settings['figure_size'] = sizes[choice][0]
            print(f"尺寸已更新为: {sizes[choice][1]}")
        elif choice == '6':
            try:
                width = float(input("宽度 (英寸): "))
                height = float(input("高度 (英寸): "))
                self.settings['figure_size'] = (width, height)
                print("自定义尺寸已设置")
            except:
                print("尺寸输入无效")
    
    def _edit_advanced(self):
        """高级设置"""
        # 网格设置
        grid = input(f"显示网格 (y/n) [{'y' if self.settings['grid'] else 'n'}]: ").strip()
        if grid:
            self.settings['grid'] = grid.lower() in ['y', 'yes', '是']
        
        # X轴标签旋转
        try:
            rotation = input(f"X轴标签旋转角度 (0-90) [{self.settings['rotation']}]: ").strip()
            if rotation:
                self.settings['rotation'] = int(rotation)
        except:
            print("角度输入无效")
        
        # 是否显示数值
        show_values = input(f"显示数值标签 (y/n) [{'y' if self.settings['show_values'] else 'n'}]: ").strip()
        if show_values:
            self.settings['show_values'] = show_values.lower() in ['y', 'yes', '是']
        
        # 文件名
        filename = input(f"保存文件名 [{self.settings['filename']}]: ").strip()
        if filename:
            self.settings['filename'] = filename
    
    def _settings_menu(self):
        """设置保存/加载菜单"""
        print("\n1. 保存当前设置")
        print("2. 加载设置")
        print("3. 重置为默认设置")
        
        choice = input("选择操作 (1-3): ").strip()
        
        if choice == '1':
            filename = input("设置文件名 [chart_settings.json]: ").strip()
            if not filename:
                filename = "chart_settings.json"
            try:
                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump(self.settings, f, indent=2, ensure_ascii=False)
                print(f"设置已保存到: {filename}")
            except Exception as e:
                print(f"保存失败: {e}")
        
        elif choice == '2':
            filename = input("设置文件名 [chart_settings.json]: ").strip()
            if not filename:
                filename = "chart_settings.json"
            try:
                with open(filename, 'r', encoding='utf-8') as f:
                    self.settings = json.load(f)
                print(f"设置已从 {filename} 加载")
            except Exception as e:
                print(f"加载失败: {e}")
        
        elif choice == '3':
            self.settings = {
                'title': 'Molar Amount of Water Vapor',
                'xlabel': 'Sample Groups',
                'ylabel': 'Molar Amount (mol)',
                'color': '#4A90E2',
                'show_values': True,
                'figure_size': (8, 6),
                'title_fontsize': 14,
                'label_fontsize': 12,
                'value_fontsize': 11,
                'filename': 'custom_chart',
                'grid': True,
                'rotation': 0,
                'bar_width': 0.8,
                'alpha': 0.8
            }
            print("设置已重置为默认值")

def main():
    """主函数"""
    editor = ChartEditor()
    
    print("=== 图表编辑器 ===")
    print("这个工具可以帮您自定义图表的所有外观设置\n")
    
    # 加载数据
    if not editor.load_data():
        return
    
    while True:
        print("\n=== 主菜单 ===")
        print("1. 编辑图表设置")
        print("2. 预览图表")
        print("3. 生成图表")
        print("4. 加载其他数据文件")
        print("0. 退出")
        
        choice = input("\n请选择 (0-4): ").strip()
        
        if choice == '1':
            editor.edit_settings()
        elif choice == '2':
            editor.preview_chart()
        elif choice == '3':
            editor._create_chart()
        elif choice == '4':
            editor.load_data()
        elif choice == '0':
            print("感谢使用图表编辑器！")
            break
        else:
            print("无效选择")

if __name__ == "__main__":
    main() 