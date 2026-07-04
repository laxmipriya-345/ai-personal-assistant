# app.py

import streamlit as st
from datetime import datetime
from utils.ai_responses import AIResponseHandler
from utils.chat_history import ChatHistoryManager
from utils.prompt_templates import PromptTemplates

# Page configuration
st.set_page_config(
    page_title="AI Personal Assistant",
    page_icon="🤖",
    layout="wide"
)

# Initialize session state
if 'ai_handler' not in st.session_state:
    st.session_state.ai_handler = AIResponseHandler()
    
if 'chat_history_manager' not in st.session_state:
    st.session_state.chat_history_manager = ChatHistoryManager()
    
if 'messages' not in st.session_state:
    st.session_state.messages = []
    
if 'current_template' not in st.session_state:
    st.session_state.current_template = "general"

# Custom CSS
st.markdown("""
    <style>
        .chat-message {
            padding: 1rem;
            border-radius: 0.5rem;
            margin-bottom: 1rem;
        }
        .user-message {
            background-color: #e3f2fd;
        }
        .assistant-message {
            background-color: #f5f5f5;
        }
        .stButton button {
            width: 100%;
        }
        .sidebar-section {
            padding: 1rem;
            margin-bottom: 1rem;
            background-color: #f0f2f6;
            border-radius: 0.5rem;
        }
    </style>
""", unsafe_allow_html=True)

def main():
    # Header
    st.title("🤖 AI Personal Assistant")
    st.caption("Your intelligent companion for everyday tasks")
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Settings")
        
        # Prompt Templates Section
        with st.expander("📝 Prompt Templates", expanded=True):
            templates = PromptTemplates.get_all_templates()
            template_names = [f"{t['name']}" for t in templates.values()]
            
            selected_template = st.selectbox(
                "Select Template",
                options=template_names,
                index=list(templates.keys()).index(st.session_state.current_template)
            )
            
            # Find selected template key
            for key, value in templates.items():
                if value["name"] == selected_template:
                    st.session_state.current_template = key
                    break
            
            st.caption(f"**Current Mode:** {selected_template}")
            
            if st.button("🔄 Reset Template"):
                st.session_state.current_template = "general"
                st.rerun()
        
        # Chat History Section
        with st.expander("📚 Chat History", expanded=True):
            history = st.session_state.chat_history_manager.load_all_chats()
            
            if history:
                for chat in history[-5:]:  # Show last 5 chats
                    with st.container():
                        col1, col2 = st.columns([3, 1])
                        with col1:
                            st.caption(f"📝 {chat.get('timestamp', '')[:10]}")
                            st.caption(f"💬 {chat.get('first_message', '')[:30]}...")
                        with col2:
                            if st.button("🗑️", key=f"del_{chat.get('id')}"):
                                st.session_state.chat_history_manager.delete_chat(chat.get('id'))
                                st.rerun()
            else:
                st.info("No chat history available")
            
            if st.button("🗑️ Clear All History"):
                st.session_state.chat_history_manager.clear_all_chats()
                st.rerun()
        
        # Statistics
        with st.expander("📊 Statistics"):
            total_messages = len(st.session_state.messages)
            st.metric("Total Messages", total_messages)
            st.metric("Chat Sessions", len(history))
            
            if st.button("🗑️ Clear Current Chat"):
                st.session_state.messages = []
                st.session_state.ai_handler.clear_history()
                st.rerun()
        
        st.divider()
        st.caption("🔒 Your data is stored locally")

    # Main chat interface
    chat_container = st.container()
    
    with chat_container:
        # Display chat messages
        for message in st.session_state.messages:
            role = message["role"]
            content = message["content"]
            
            if role == "user":
                st.markdown(f"""
                    <div class="chat-message user-message">
                        <strong>👤 You:</strong><br>
                        {content}
                    </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                    <div class="chat-message assistant-message">
                        <strong>🤖 Assistant:</strong><br>
                        {content}
                    </div>
                """, unsafe_allow_html=True)
    
    # Input area
    with st.container():
        st.divider()
        col1, col2 = st.columns([6, 1])
        
        with col1:
            user_input = st.text_input(
                "Type your message...",
                key="user_input",
                placeholder="How can I help you today?",
                label_visibility="collapsed"
            )
        
        with col2:
            send_button = st.button("📤 Send", use_container_width=True)
    
    # Handle user input
    if send_button and user_input:
        # Get selected template
        template = PromptTemplates.get_template(st.session_state.current_template)
        system_prompt = template["prompt"]
        
        # Add user message
        st.session_state.messages.append({
            "role": "user",
            "content": user_input
        })
        
        # Generate AI response
        with st.spinner("🤔 Thinking..."):
            ai_response = st.session_state.ai_handler.generate_response(
                user_input,
                system_prompt
            )
        
        # Add AI response
        st.session_state.messages.append({
            "role": "assistant",
            "content": ai_response
        })
        
        # Save to history (when it's a new conversation)
        if len(st.session_state.messages) == 2:  # First exchange
            st.session_state.chat_history_manager.save_chat({
                "first_message": user_input,
                "template_used": st.session_state.current_template,
                "message_count": len(st.session_state.messages)
            })
        
        # Rerun to update display
        st.rerun()

if __name__ == "__main__":
    main()