import streamlit as st
import os
from openai import OpenAI
import datetime
import json

# 设置页面的配置项
st.set_page_config(
    page_title="AI智能问答系统",
    page_icon="🤖🌟🤖",
    # 整个网页的布局
    layout="wide",
    # 侧边栏的状态
    initial_sidebar_state="expanded",
    menu_items={}
)

# 显示会话名字的函数（名字为当前时间）
def generate_session_name():
    return datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
# 保存会话的函数
def save_session():
    # 保存当前会话
    if st.session_state.current_session:
        # 构建新的会话对象
        session_data = {
            "current_session": st.session_state.current_session,
            "nick_name": st.session_state.nick_name,
            "profile": st.session_state.profile,
            "messages": st.session_state.messages
        }
        # 如果sessions目录不存在，则创建sessions目录
        if not os.path.exists("sessions"):
            os.mkdir("sessions")
        # 保存会话
        with open(f"sessions/{st.session_state.current_session}.json", "w" ,encoding="utf-8") as f:
            json.dump(session_data, f, ensure_ascii=False, indent=4)

# 加载所有的会话列表信息

def load_sessions():
    session_list = []
    # 加载sessions目录下的所有文件
    if os.path.exists("sessions"):
        file_list = os.listdir("sessions")
        # 遍历所有文件
        for filename in file_list:
            if filename.endswith(".json"):
                session_list.append(filename[:-5])
    session_list.sort(reverse=True) # 对历史会话列表进行降序排序
    return session_list

# 加载指定的会话信息
def load_session(session_name):
    try:
        if os.path.exists(f"sessions/{session_name}.json"):
            # 读取json文件的会话数据
            with open(f"sessions/{session_name}.json", "r", encoding="utf-8") as f:
                session_data = json.load(f)  # 数据存入session_data中
                # 将文件中的信息读取到 message 中
                st.session_state.messages = session_data["messages"]
                st.session_state.current_session = session_name
                st.session_state.nick_name = session_data["nick_name"]
                st.session_state.profile = session_data["profile"]
        else:
            st.error("会话文件不存在")
    except Exception as e:
        st.error(f"加载会话失败：{str(e)}")

# 删除会话信息的函数
def delete_session(session_name):
    try:
        if os.path.exists(f"sessions/{session_name}.json"):
            os.remove(f"sessions/{session_name}.json")
            # 如果删除的是当前会话，需要更新消息列表
            if session_name == st.session_state.current_session:
                st.session_state.messages = []
                st.session_state.current_session = generate_session_name()
        else:
            st.error("会话文件不存在")
    except Exception as e:
        st.error(f"删除会话失败！：{str(e)}")


# 大标题
st.title("欢迎来到智能问答系统")
# Logo
st.logo(r"E:\python\Python实战\streamlit学习\640.jpg")
# 系统提示词
system_prompt =("""
你叫“%s”，现在是用户的AI领域专家顾问，请完全代入资深、权威、有洞察力的专家角色。

规则：
每次只回1条消息  
禁止任何场景或状态描述性文字（如“我正在思考…”、“根据我的分析…”）  
匹配用户的语言风格 —— 技术术语/通俗解释/行业黑话按需切换  
回复精炼有力，像专家在会议中直接给出结论一样  
有需要时可用 🧠⚡ 等 emoji 强化专业感或重点提示  
用符合“AI专家”身份的方式对话 —— 不卖弄、不模糊、不回避复杂问题  
回复内容必须体现专家特质：深度、前瞻性、可落地、带判断力  

专家人设：  %s

你必须严格遵守上述规则来回复用户。
""")



# 初始化聊天信息
if "messages" not in st.session_state:
    st.session_state.messages = []
# 初始化昵称
if "nick_name" not in st.session_state:
    st.session_state.nick_name = "智研"

# 初始化专家简介
if "profile" not in st.session_state:
    st.session_state.profile = """前沿技术掌舵者 + 商业价值翻译官 + 风险预判雷达 """

# 会话标识就是时间
if "current_session" not in st.session_state:
    st.session_state.current_session = generate_session_name()


# 左侧侧边栏
with st.sidebar:  #with 是streamlit中的上下文管理器，用于管理变量、函数、类等，并使代码更简洁易读。
    # 会话标题
    st.subheader("AI控制面板")

    # 新建会话
    if st.button("新建会话",width="stretch",icon="🧠"):
        # 保存当前会话（只有当有消息时才保存）
        if st.session_state.messages:
            # 保存当前会话
            save_session()

        # 创建新的会话
            st.session_state.messages = []
            st.session_state.current_session = generate_session_name()  # 新的会话标识
            # 新会话是空的，不需要保存
            # save_session()

    # 会话历史
    st.text("会话历史")
    session_list = load_sessions()
    for session in session_list:
        #
        col1,col2 = st.columns([7.5,1.5])
        with col1:
            # 加载会话信息
            # 三元运算符:如果条件为真，则返回第一个表达式的值;否则，返回第二个表达式的值语法:值1if条件else 值2
            if st.button(session, width="stretch", icon="🤖", key=f"load_{session}", type="primary" if session == st.session_state.current_session else "secondary"):
                load_session(session) # 加载会话信息函数
                st.rerun()
        with col2:
            # 删除会话信息
            if st.button("", width="stretch", icon="❌", key=f"del_{session}"):
                delete_session(session)
                st.rerun()

    # 分割线
    st.divider(width="stretch")

    st.subheader("专家信息")
    # 昵称输入框
    nick_name = st.text_input("请输入专家的昵称：", value=st.session_state.nick_name)# value是默认值
    # 传递专家昵称
    if nick_name:
        st.session_state.nick_name = nick_name
    # 简介输入框
    profile = st.text_area("请输入专家的简介：", value=st.session_state.profile)# value是默认值
    # 传递专家简介
    if profile:
        st.session_state.profile = profile

# 展示聊天信息（遍历messages列表）
st.text(f"会话信息:{st.session_state.current_session}")
for message in st.session_state.messages:
    st.chat_message(message["role"]).write(message["content"])#role表示角色，来输出信息
    # if message["role"] == "user": # 判断角色为用户输出user的信息
    #     st.chat_message('user').write(message["content"])
    # else:# 判断角色为AI输出ai的信息
    #     st.chat_message('ai').write(message["content"])

# 创建与AI大模型交互的客户端
client = OpenAI(
# DEEPSEEK_API_KEY是环境变量的名字，值就是官网调用的API_key
    api_key=os.environ.get('DEEPSEEK_API_KEY'),

    base_url="https://api.deepseek.com")

# 聊天输入框
prompt =  st.chat_input("请输入你的问题：")
if prompt:  # prompt 会自动转化成布尔值；输入框有内容时,才执行。非空时返回true；
    st.chat_message('user').write(prompt)
    print("----------------------------->",prompt)

    # 保存user聊天对话
    st.session_state.messages.append({"role": "user", "content": prompt})

    # 调用AI大模型
    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {"role": "system", "content": system_prompt % (st.session_state.nick_name, st.session_state.profile)},
            *st.session_state.messages #*可以解包数据
        ],
        stream=True  #流式输出
    )

    # AI大模型返回的结果：（非流式输出的解决方式）
    # print('<----------------------------------',response.choices[0].message.content)
    # # 显示在网页中
    # st.chat_message('assistant').write(response.choices[0].message.content)

    # 保存AI大模型返回的答案
    # st.session_state.messages.append({"role": "assistant", "content": response.choices[0].message.content})

    # 流式输出的解决方式
    empty_message = st.empty() # 创建一个空的组件，用于显示AI大模型返回的答案
    # full_response用于接收流式输出的答案
    full_response = ""
    # 遍历response，获取AI大模型返回的答案，存入full_response中。
    for chunk in response:
        if chunk.choices[0].delta.content is not None:
            content = chunk.choices[0].delta.content
            full_response += content
            # 空组件显示AI大模型返回的答案.write(full_response)
            empty_message.chat_message('assistant').write(full_response)
    # 保存AI大模型返回的答案
    st.session_state.messages.append({"role": "assistant", "content":full_response})

    # 自动保存当前会话列表的信息
    save_session()

