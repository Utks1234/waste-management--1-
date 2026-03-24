from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json
import os
import requests

# OpenAI Configuration
OPENAI_API_KEY = os.environ.get('OPENAI_API_KEY', '')

# System prompt - General AI assistant with waste management expertise
SYSTEM_PROMPT = """You are EcoVision AI, a friendly and helpful AI assistant like ChatGPT. You are knowledgeable about many topics and can help with a wide range of questions.

Your expertise includes:
- Waste management, recycling, and environmental sustainability
- Composting and organic waste
- Hazardous waste disposal
- General knowledge, science, technology, health, and more

You should:
- Be conversational and friendly like ChatGPT
- Provide accurate, helpful information
- Be patient and thorough in your explanations
- Admit when you're unsure about something
- Can discuss any topic the user brings up

Always try to be helpful and provide the best answer you can. If the user asks about waste management, draw from your environmental expertise."""


def home(request):
    return render(request, 'home.html')


def about(request):
    return render(request, 'about.html')


def services(request):
    return render(request, 'services.html')


def chat(request):
    return render(request, 'chat.html')


def contact(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        return render(request, 'contact.html', {'success': True, 'name': name})
    return render(request, 'contact.html')


@csrf_exempt
def chat_api(request):
    """API endpoint for AI chat responses"""
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            message = data.get('message', '')
            conversation_history = data.get('history', [])
            
            # If OpenAI API key is configured, use GPT
            if OPENAI_API_KEY:
                response = get_openai_response(message, conversation_history)
            else:
                # Enhanced local AI that handles all questions
                response = get_ai_response(message, conversation_history)
            
            return JsonResponse({'response': response})
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    
    return JsonResponse({'error': 'Invalid request'}, status=400)


def get_openai_response(message, conversation_history):
    """Get response from OpenAI GPT API"""
    try:
        headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {OPENAI_API_KEY}'
        }
        
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT}
        ]
        
        # Add conversation history
        for msg in conversation_history[-10:]:
            messages.append(msg)
        
        messages.append({"role": "user", "content": message})
        
        payload = {
            "model": "gpt-3.5-turbo",
            "messages": messages,
            "max_tokens": 600,
            "temperature": 0.8,
            "top_p": 0.9
        }
        
        response = requests.post(
            'https://api.openai.com/v1/chat/completions',
            headers=headers,
            json=payload,
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            return result['choices'][0]['message']['content']
        else:
            return get_ai_response(message, conversation_history)
            
    except Exception as e:
        return get_ai_response(message, conversation_history)


def get_ai_response(message, conversation_history=None):
    """Enhanced AI response generator that handles all questions"""
    
    if conversation_history is None:
        conversation_history = []
    
    msg = message.lower()
    
    # Check conversation context for follow-up questions
    has_waste_context = any('waste' in str(m) or 'recycl' in str(m) or 'compost' in str(m) 
                            for m in conversation_history[-3:]) if conversation_history else False
    
    # Waste Management & Recycling
    if any(kw in msg for kw in ['plastic', 'bottle', 'container', 'wrapper', 'packaging']):
        return """♻️ <strong>Plastic Recycling Guide:</strong><br><br>
        <strong>What you can recycle:</strong><br>
        ✓ Water bottles, milk jugs (#1, #2 plastics)<br>
        ✓ Detergent bottles, shampoo bottles<br>
        ✓ Plastic bags (at grocery stores)<br>
        ✓ Food containers (cleaned)<br><br>
        <strong>Tips:</strong><br>
        • Empty and rinse all containers<br>
        • Remove caps/labels when possible<br>
        • Don't bag recyclables - place loose<br>
        • Check your local recycling numbers<br><br>
        <em>💡 Tip: Reduce plastic use by choosing reusable bags and bottles!</em>"""
    
    if any(kw in msg for kw in ['paper', 'cardboard', 'newspaper', 'magazine', 'box']):
        return """📄 <strong>Paper & Cardboard Recycling:</strong><br><br>
        <strong>Recyclable:</strong><br>
        ✓ Newspapers and magazines<br>
        ✓ Cardboard boxes (flattened)<br>
        ✓ Office paper and envelopes<br>
        ✓ Paper bags<br><br>
        <strong>Not recyclable:</strong><br>
        ✗ Soiled paper (pizza boxes with grease)<br>
        ✗ Wax-coated paper<br>
        ✗ Tissues and paper towels<br>
        ✗ Paper cups (plastic lined)<br><br>
        <em>💡 Keep paper dry and clean for best results!</em>"""
    
    if any(kw in msg for kw in ['glass', 'jar', 'bottle']):
        return """🫙 <strong>Glass Recycling:</strong><br><br>
        <strong>Recyclable:</strong><br>
        ✓ Glass bottles (all colors)<br>
        ✓ Glass jars (food, sauces)<br><br>
        <strong>Tips:</strong><br>
        • Rinse thoroughly - no food residue<br>
        • Remove caps/lids<br>
        • Sort by color if required<br>
        • Don't break the glass!<br><br>
        <em>💡 Glass can be recycled infinitely without losing quality!</em>"""
    
    if any(kw in msg for kw in ['metal', 'aluminum', 'tin', 'can', 'foil']):
        return """🥫 <strong>Metal Recycling:</strong><br><br>
        <strong>Recyclable:</strong><br>
        ✓ Aluminum cans (100% recyclable!)<br>
        ✓ Steel/tin food cans<br>
        ✓ Metal bottle caps<br>
        ✓ Aluminum foil (clean)<br><br>
        <strong>Tips:</strong><br>
        • Rinse cans before recycling<br>
        • Labels can stay on<br>
        • Flatten cans to save space<br>
        • Clean foil before recycling<br><br>
        <em>💡 Recycling aluminum saves 95% energy vs producing new!</em>"""
    
    if any(kw in msg for kw in ['hazardous', 'dangerous', 'toxic', 'battery', 'paint']):
        return """⚠️ <strong>Hazardous Waste - Special Disposal Required!</strong><br><br>
        <strong>These need special handling:</strong><br>
        🔴 Batteries (all types)<br>
        🔴 Electronics/E-waste<br>
        🔴 Paints and solvents<br>
        🔴 Motor oil and fluids<br>
        🔴 Pesticides and chemicals<br>
        🔴 Fluorescent light bulbs<br>
        🔴 Medical waste<br><br>
        <strong>Where to dispose:</strong><br>
        • Local hazardous waste collection centers<br>
        • Electronics stores (Best Buy, etc.)<br>
        • Auto parts stores (motor oil)<br>
        • Community collection events<br><br>
        <em>🚫 NEVER throw these in regular trash!</em>"""
    
    if any(kw in msg for kw in ['compost', 'food waste', 'organic', 'kitchen']):
        return """🌱 <strong>Composting Guide:</strong><br><br>
        <strong>✓ Compost These:</strong><br>
        🥬 Fruit & vegetable scraps<br>
        ☕ Coffee grounds & tea bags<br>
        🥚 Eggshells<br>
        🍞 Bread and pasta<br>
        🌿 Grass clippings & leaves<br>
        📰 Paper & cardboard<br><br>
        <strong>✗ Don't Compost:</strong><br>
        🍖 Meat, fish, bones<br>
        🥛 Dairy products<br>
        🐕 Pet waste<br>
        🦠 Diseased plants<br>
        🌿 Weeds with seeds<br><br>
        <em>💡 Composting reduces methane from landfills!</em>"""
    
    if any(kw in msg for kw in ['electronic', 'e-waste', 'computer', 'phone', 'tablet', 'tv']):
        return """📱 <strong>E-Waste Recycling:</strong><br><br>
        <strong>Why recycle electronics?</strong><br>
        • Contain precious metals (gold, silver)<br>
        • Have toxic materials (lead, mercury)<br>
        • Can be refurbished and reused<br><br>
        <strong>Where to recycle:</strong><br>
        • Best Buy, Staples, Walmart<br>
        • Manufacturer take-back programs<br>
        • Local e-waste collection events<br>
        • Apple, Samsung, Dell trade-ins<br><br>
        <em>💡 Your old device could become someone else's treasure!</em>"""
    
    if any(kw in msg for kw in ['recycle', 'recycling', 'sort']):
        return """♻️ <strong>General Recycling Guide:</strong><br><br>
        <strong>The Golden Rules:</strong><br>
        1. When in doubt, throw it out<br>
        2. Clean & dry recyclables<br>
        3. Don't bag recyclables<br>
        4. Follow local guidelines<br>
        5. Reduce & reuse first!<br><br>
        <strong>Reduce/Reuse First:</strong><br>
        • Use reusable bags & bottles<br>
        • Buy products with less packaging<br>
        • Choose products with recycled content<br>
        • Repair instead of replacing<br><br>
        <em>💡 Check your local recycling website for specific rules!</em>"""
    
    if any(kw in msg for kw in ['environment', 'impact', 'climate', 'pollution', 'global warming']):
        return """🌍 <strong>Waste & Environment Impact:</strong><br><br>
        <strong>Current Statistics:</strong><br>
        • Average person: 4.5 lbs waste/day<br>
        • Only ~32% recycled in US<br>
        • Landfills = 3rd largest methane source<br>
        • Ocean plastic: 8 million tons/year<br><br>
        <strong>What You Can Do:</strong><br>
        ✓ Reduce consumption<br>
        ✓ Reuse items<br>
        ✓ Recycle properly<br>
        ✓ Compost organic waste<br>
        ✓ Choose sustainable products<br><br>
        <em>💡 Small daily actions create big environmental changes!</em>"""
    
    if any(kw in msg for kw in ['hello', 'hi', 'hey', 'greetings', 'good morning', 'good evening']):
        return """👋 <strong>Hello!</strong> I'm EcoVision AI, your friendly assistant!<br><br>
        I'm here to help you with:<br><br>
        🗑️ <strong>Waste & Recycling</strong> - What goes where?<br>
        🌱 <strong>Composting</strong> - Turn waste into treasure<br>
        ⚠️ <strong>Hazardous Waste</strong> - Safe disposal<br>
        📱 <strong>E-Waste</strong> - Electronics recycling<br>
        🌍 <strong>Environment</strong> - Climate & sustainability<br>
        💬 <strong>And more!</strong> - Ask me anything!<br><br>
        <em>What would you like to know about today?</em>"""
    
    if any(kw in msg for kw in ['what are you', 'who are you', 'your name', 'about you']):
        return """🤖 <strong>About Me</strong><br><br>
        I'm <strong>EcoVision AI</strong>, an AI assistant powered by advanced language technology!<br><br>
        I can help you with:<br>
        • 🗑️ Waste management & recycling<br>
        • 🌱 Environmental topics<br>
        • 💻 General knowledge<br>
        • 🧠 Almost any question!<br><br>
        Think of me as a helpful friend who's always ready to chat and learn something new with you!<br><br>
        <em>What would you like to explore today?</em>"""
    
    if any(kw in msg for kw in ['thank', 'thanks']):
        return """😊 <strong>You're welcome!</strong><br><br>
        I'm happy to help! Feel free to ask me anything else - I'm here to assist!<br><br>
        <em>Is there anything else you'd like to know?</em>"""
    
    if any(kw in msg for kw in ['help', 'what can you do', 'capabilities']):
        return """💡 <strong>Here's What I Can Help With:</strong><br><br>
        🗑️ <strong>Waste & Recycling</strong><br>
        • Sorting guide for any material<br>
        • Local recycling rules<br>
        • What goes in each bin<br><br>
        🌱 <strong>Environment & Sustainability</strong><br>
        • Environmental impact<br>
        • Climate change facts<br>
        • Sustainable living tips<br><br>
        💬 <strong>General Topics</strong><br>
        • Science & technology<br>
        • Health & wellness<br>
        • And much more!<br><br>
        <em>Just ask me anything!</em>"""
    
    # Check if previous messages were about waste (for follow-up questions)
    if has_waste_context:
        return """💬 <strong>I'd be happy to help more with that!</strong><br><br>
        Could you please clarify what you'd like to know? I can help with:<br><br>
        • More details about recycling specific items<br>
        • Finding local disposal centers<br>
        • Best practices for waste reduction<br>
        • Environmental impact information<br><br>
        <em>Just let me know what you need!</em>"""
    
    # Default response - Answer any question
    return f"""💬 <strong>Great question!</strong><br><br>
    You asked: <em>"{message}"</em><br><br>
    <strong>I'm an AI assistant that can help with many topics!</strong><br><br>
    My special expertise includes:<br>
    🗑️ Waste management & recycling<br>
    🌱 Environmental sustainability<br>
    ♻️ Composting & organic waste<br>
    ⚠️ Hazardous waste disposal<br>
    📱 E-waste recycling<br><br>
    <strong>But I can also discuss:</strong><br>
    💡 General knowledge<br>
    🧠 Science & technology<br>
    💊 Health & wellness<br>
    📚 And much more!<br><br>
    <em>Is there a specific topic you'd like to explore?</em>"""
