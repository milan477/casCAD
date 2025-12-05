"""
ClAuDe - Utilité pour tester l'API et générer des designs

Usage:
    python test_api.py --description "Create a 100mm cube" --style functional
    python test_api.py --chat "How do I create a hole?"
"""

import requests
import json
import argparse
from typing import Dict, Any

# Configuration
API_BASE_URL = "http://localhost:8000"
API_DESIGN = f"{API_BASE_URL}/api/design"
API_CHAT = f"{API_BASE_URL}/api/chat"
API_HEALTH = f"{API_BASE_URL}/api/health"

def check_health() -> bool:
    """Vérifier que l'API est disponible"""
    try:
        response = requests.get(API_HEALTH, timeout=2)
        if response.status_code == 200:
            print("✅ API is healthy")
            return True
    except Exception as e:
        print(f"❌ API is not responding: {e}")
        return False

def generate_design(description: str, style: str = "functional", units: str = "mm") -> Dict[str, Any]:
    """Générer un design à partir d'une description"""
    print(f"\n📝 Generating design: {description}")
    print(f"   Style: {style}, Units: {units}")
    
    payload = {
        "description": description,
        "style": style,
        "units": units
    }
    
    try:
        response = requests.post(API_DESIGN, json=payload, timeout=10)
        
        if response.status_code == 200:
            design = response.json()
            print(f"\n✅ Design generated successfully!")
            print(f"   Design ID: {design['design_id']}")
            print(f"   Shape: {design['parameters']['shape_type']}")
            print(f"   Status: {design['status']}")
            print(f"\n🔧 Parameters:")
            print(json.dumps(design['parameters'], indent=2))
            print(f"\n📄 Script preview (first 500 chars):")
            print(design['freecad_script'][:500] + "...\n")
            
            return design
        else:
            print(f"❌ Error: {response.status_code}")
            print(f"   {response.json()}")
            return None
    
    except Exception as e:
        print(f"❌ Request failed: {e}")
        return None

def chat_with_claude(message: str) -> str:
    """Discuter avec Claude"""
    print(f"\n💬 Chatting: {message}")
    
    payload = {
        "content": message,
        "role": "user"
    }
    
    try:
        response = requests.post(API_CHAT, json=payload, timeout=10)
        
        if response.status_code == 200:
            result = response.json()
            print(f"\n✅ Response received:")
            print(f"\n{result['response']}\n")
            return result['response']
        else:
            print(f"❌ Error: {response.status_code}")
            print(f"   {response.json()}")
            return None
    
    except Exception as e:
        print(f"❌ Request failed: {e}")
        return None

def save_script(design: Dict[str, Any], filename: str = None):
    """Sauvegarder le script généré"""
    if filename is None:
        filename = f"{design['design_id']}_design.py"
    
    with open(filename, 'w') as f:
        f.write(design['freecad_script'])
    
    print(f"💾 Script saved to: {filename}")

def main():
    parser = argparse.ArgumentParser(
        description="ClAuDe API Test Utility",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python test_api.py --health
  python test_api.py --description "Create a 100mm cube"
  python test_api.py --description "Box 200x150x100mm" --style aesthetic --units mm
  python test_api.py --chat "How do I create a hole?"
  python test_api.py --description "Simple box" --save my_design.py
        """
    )
    
    parser.add_argument(
        '--health',
        action='store_true',
        help='Check API health status'
    )
    
    parser.add_argument(
        '--description',
        type=str,
        help='Design description (e.g., "Create a 100mm cube")'
    )
    
    parser.add_argument(
        '--style',
        type=str,
        default='functional',
        choices=['functional', 'aesthetic', 'minimal', 'complex'],
        help='Design style (default: functional)'
    )
    
    parser.add_argument(
        '--units',
        type=str,
        default='mm',
        choices=['mm', 'cm', 'm', 'inches'],
        help='Units (default: mm)'
    )
    
    parser.add_argument(
        '--chat',
        type=str,
        help='Chat message (e.g., "How do I create a hole?")'
    )
    
    parser.add_argument(
        '--save',
        type=str,
        help='Save generated script to file'
    )
    
    args = parser.parse_args()
    
    print("🚀 ClAuDe API Test Utility")
    print("=" * 50)
    
    # Check health
    if not check_health():
        print("\n⚠️  Please start the backend first:")
        print("   cd backend && python main.py")
        return
    
    # Process commands
    if args.health:
        return
    
    if args.description:
        design = generate_design(args.description, args.style, args.units)
        if design and args.save:
            save_script(design, args.save)
    
    elif args.chat:
        chat_with_claude(args.chat)
    
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
