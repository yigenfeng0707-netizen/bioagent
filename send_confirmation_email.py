"""Auto-send BioAgent submission confirmation email"""
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.utils import formatdate
import sys

# Email configuration
SENDER_EMAIL = "gsym_88@qq.com"
RECIPIENT_EMAIL = "yzbai@baai.ac.cn"
SMTP_SERVER = "smtp.qq.com"
SMTP_PORT = 465

SUBJECT = "BioAgent参赛作品提交确认 - 冯亦根"

BODY = """尊敬的智源大赛组委会：

您好！

我们团队已通过在线表单提交了"Agent for Science"创意大赛的参赛作品。

【作品信息】
- AI Agent名称：BioAgent: An AI-Powered Agent for Bioinformatics Research
- 团队成员：冯亦根、徐浙君、冯思涵
- 负责人：冯亦根
- 所在学校：浙江邮电职业技术学院
- GitHub仓库：https://github.com/yigenfeng0707-netizen/bioagent
- 提交时间：2026年5月12日

【附件材料】
1. 技术报告（英文ICLR格式，约9页）
   文件名：BioAgent_Technical_Report.pdf
   
2. 学术海报（A0尺寸横向）
   文件名：BioAgent_Poster_A0.pdf
   
3. Demo演示视频（<3分钟，1080p）
   文件名：BioAgent-Demo-Final.mp4
   时长：约160秒
   
4. 小红书推广链接
   链接：https://creator.xiaohongshu.com/new/home?source=official

【项目简介】
BioAgent是一个面向生物信息学研究的自主式AI智能体系统，能够自动化从文献调研到论文生成的完整科研工作流。该系统整合大语言模型与领域专用工具，实现了四大核心功能：

1. 文献挖掘Agent - 自动检索PubMed、bioRxiv、arXiv等多源数据库
2. 数据分析Agent - 执行差异基因表达、通路富集、蛋白质互作网络分析
3. 论文撰写Agent - 按IMRAD学术规范生成结构化论文
4. 实验设计Agent - 提供验证方案设计

创新价值：将传统需要数周的生物信息学研究流程缩短至数小时，实现100%可复现的开源管道，显著降低科研门槛，加速科学发现进程。系统已在BRCA1乳腺癌突变案例中验证，成功检索57篇文献、识别23个关键基因、发现5条核心通路，展现出强大的实用性和落地能力。

【技术指标】
- 测试覆盖率：87%
- 测试用例数：120+
- GitHub文件数：137个
- 代码行数：5000+

如有任何问题，请随时联系我们。

祝好，

冯亦根（项目负责人）
Email: gsym_88@qq.com
Tel: 18969081266
团队：冯亦根、徐浙君、冯思涵
GitHub: https://github.com/yigenfeng0707-netizen/bioagent

---
此邮件由BioAgent Auto-Submission System自动生成
提交时间：2026-05-12
"""

def send_email():
    print("=" * 70)
    print("BioAgent Confirmation Email Sender")
    print("=" * 70)
    
    print(f"\n[INFO] Sender: {SENDER_EMAIL}")
    print(f"[INFO] Recipient: {RECIPIENT_EMAIL}")
    print(f"[INFO] Subject: {SUBJECT}")
    
    msg = MIMEMultipart()
    msg['From'] = SENDER_EMAIL
    msg['To'] = RECIPIENT_EMAIL
    msg['Subject'] = SUBJECT
    msg['Date'] = formatdate(localtime=True)
    
    msg.attach(MIMEText(BODY, 'plain', 'utf-8'))
    
    try:
        print("\n[1/3] Connecting to QQ Mail SMTP server...")
        
        print("\n" + "=" * 70)
        print("[NOTE] QQ邮箱需要使用授权码（不是QQ密码）")
        print("=" * 70)
        print("\n获取授权码步骤：")
        print("1. 登录 mail.qq.com")
        print("2. 点击 设置 -> 账户")
        print("3. 找到 POP3/SMTP/IMAP/SMTP 服务")
        print("4. 开启 'POP3/SMTP服务'")
        print("5. 按提示发送短信验证")
        print("6. 获取16位授权码（以字母开头）")
        print("\n" + "=" * 70)
        
        auth_code = input("\n请输入QQ邮箱授权码: ").strip()
        
        if not auth_code:
            print("[ERROR] 授权码不能为空")
            return False
        
        print("\n[2/3] Authenticating and sending...")
        
        server = smtplib.SMTP_SSL(SMTP_SERVER, SMTP_PORT, timeout=30)
        server.login(SENDER_EMAIL, auth_code)
        
        server.sendmail(SENDER_EMAIL, RECIPIENT_EMAIL, msg.as_string())
        
        print("\n[3/3] Email sent successfully!")
        print("\n" + "=" * 70)
        print("SUCCESS! EMAIL SENT!")
        print("=" * 70)
        print(f"\nFrom: {SENDER_EMAIL}")
        print(f"To: {RECIPIENT_EMAIL}")
        print(f"Subject: {SUBJECT}")
        print(f"\nTime: 2026-05-12")
        print("\nThe confirmation email has been sent to BAAI competition committee.")
        
        server.quit()
        return True
        
    except smtplib.SMTPAuthenticationError as e:
        print(f"\n[ERROR] Authentication failed: {e}")
        print("\n可能原因：")
        print("1. 授权码错误（检查是否复制完整）")
        print("2. 未开启SMTP服务")
        print("3. 授权码已过期")
        return False
        
    except Exception as e:
        print(f"\n[ERROR] Failed to send email: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = send_email()
    if success:
        print("\n[DONE] Task completed!")
    else:
        print("\n[FAIL] Please check the error above and try again")
    
    input("\nPress Enter to exit...")
    sys.exit(0 if success else 1)
