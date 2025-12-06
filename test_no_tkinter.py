#!/usr/bin/env python3
"""测试无tkinter环境下的多文件折线图系统"""

import sys
import os
sys.path.append('.')

# 模拟无tkinter环境
import builtins
original_import = builtins.__import__

def mock_import(name, *args, **kwargs):
    if name == 'tkinter' or name.startswith('tkinter.'):
        raise ImportError(f"No module named '{name}'")
    return original_import(name, *args, **kwargs)

builtins.__import__ = mock_import

try:
    from water_mol_calculator import MultiFileLineplotSystem
    
    # 创建系统实例
    system = MultiFileLineplotSystem()
    
    print("🧪 测试无tkinter环境下的多文件折线图系统")
    print("=" * 50)
    
    # 测试误差参数输入
    print("\n✅ 设置误差参数...")
    system.error_params = {
        'pressure': 0.008,  # 0.8%
        'volume': 0.01,     # 1.0%
        'temperature': 0.05, # 5.0%
        'total': 0.068      # 6.8%
    }
    print("   压力误差：±0.8%")
    print("   体积误差：±1.0%")
    print("   温度误差：±5.0%")
    print("   总误差：±6.8%")
    
    # 测试文件选择（使用演示文件）
    print("\n✅ 选择演示文件...")
    demo_files = [f for f in os.listdir('.') if f.startswith('demo_series_') and f.endswith('.csv')]
    if demo_files:
        system.data_files = demo_files
        print(f"   已选择 {len(demo_files)} 个演示文件：{', '.join(demo_files)}")
        
        # 测试文件读取和处理
        print("\n✅ 读取并处理文件...")
        if system.read_and_process_files():
            print(f"   成功处理 {len(system.processed_data)} 个文件")
            
            # 测试图表生成
            print("\n✅ 生成对比图表...")
            if system.plot_comparison_with_errorbars():
                print("   图表生成成功！")
                print("\n🎉 无tkinter环境测试完全通过！")
            else:
                print("   ❌ 图表生成失败")
        else:
            print("   ❌ 文件处理失败")
    else:
        print("   ❌ 未找到演示文件")
        
except Exception as e:
    print(f"❌ 测试失败：{e}")
    import traceback
    traceback.print_exc()
finally:
    # 恢复原始导入函数
    builtins.__import__ = original_import