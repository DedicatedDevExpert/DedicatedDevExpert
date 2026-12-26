"""Gera o formation-card.svg. Uso: python gerar_formation_card.py"""
from pathlib import Path

SVG = """
    <svg
        xmlns="http://www.w3.org/2000/svg"
        width="320"
        height="190"
        viewBox="0 0 320 190"
        role="img"
    >
        <title>Formação em Ciência de Dados</title>

        <defs>
            
    <linearGradient
        id="card-bg"
        x1="0%" y1="0%"
        x2="100%" y2="0%"
    >
        <stop offset="0%" stop-color="#010409"/>
        <stop offset="100%" stop-color="#151B23"/>
    </linearGradient>
    
    <linearGradient
        id="card-border"
        x1="0%" y1="0%"
        x2="100%" y2="0%"
    >
        <stop offset="0%" stop-color="#3FB950"/>
        <stop offset="100%" stop-color="#4493F8"/>
    </linearGradient>
    
    <linearGradient
        id="card-accent"
        x1="0%" y1="0%"
        x2="100%" y2="0%"
    >
        <stop offset="0%" stop-color="#3FB950"/>
        <stop offset="100%" stop-color="#F0F6FC"/>
    </linearGradient>
    
        </defs>

        
    <rect width="320" height="190" rx="15"
          fill="url(#card-bg)"
          stroke="url(#card-border)" stroke-width="1.5"/>
    

    <rect x="1" y="1" width="318" height="4" rx="2"
          fill="url(#card-accent)"/>
    

    <circle cx="53" cy="67" r="27"
            fill="#12333D" stroke="#3FB950" stroke-width="1.5"/>

    <path d="M34 63 L53 53 L72 63 L53 73 Z"
          fill="none" stroke="#3FB950"
          stroke-width="2" stroke-linejoin="round"/>

    <path d="M41 67 V77 Q53 85 65 77 V67"
          fill="none" stroke="#3FB950" stroke-width="2"/>

    <path d="M72 63 V76"
stroke="#4493F8" stroke-width="2"
          stroke-linecap="round"/>
    

    <circle cx="53" cy="67" r="31"
fill="none" stroke="#4493F8"
            stroke-width="1" opacity="0">
        <animate attributeName="opacity"
                 values="0;0.5;0"
                 dur="3s"
                 repeatCount="indefinite"/>
        <animate attributeName="r"
                 values="27;34;27"
                 dur="3s"
                 repeatCount="indefinite"/>
    </circle>
    

    <text
        x="95"
        y="48"
        fill="#4493F8"
        font-family="'JetBrains Mono', Consolas, monospace"
        font-size="11"
        font-weight="700"
    >FORMAÇÃO</text>
    

    <text
        x="95"
        y="77"
        fill="#F0F6FC"
        font-family="'Segoe UI', Inter, Roboto, Arial, sans-serif"
        font-size="19"
        font-weight="700"
    >Ciência de Dados</text>
    

    <rect x="95" y="91" width="92" height="23"
          rx="11.5" fill="#151B23"
          stroke="#3FB950" stroke-width="1"/>
    

    <text
        x="108"
        y="107"
        fill="#1F6FEB"
        font-family="'JetBrains Mono', Consolas, monospace"
        font-size="10"
        font-weight="700"
    >CONCLUÍDO</text>
    

    <g stroke="#4493F8" stroke-width="1.5" fill="none">
        <path d="M35 145 L75 132 L115 151 L155 128 L195 143 L235 124 L275 139"
              opacity="0.55">
            <animate attributeName="stroke-dasharray"
                     values="0 400;400 0"
                     dur="5s"
                     repeatCount="indefinite"/>
        </path>
    </g>
    

        <circle cx="35" cy="145" r="3.5"
                fill="#3FB950">
            <animate attributeName="opacity"
                     values="0.35;1;0.35"
                     dur="2.5s"
                     begin="0.0s"
                     repeatCount="indefinite"/>
        </circle>
        

        <circle cx="75" cy="132" r="3.5"
                fill="#3FB950">
            <animate attributeName="opacity"
                     values="0.35;1;0.35"
                     dur="2.5s"
                     begin="0.25s"
                     repeatCount="indefinite"/>
        </circle>
        

        <circle cx="115" cy="151" r="3.5"
                fill="#3FB950">
            <animate attributeName="opacity"
                     values="0.35;1;0.35"
                     dur="2.5s"
                     begin="0.5s"
                     repeatCount="indefinite"/>
        </circle>
        

        <circle cx="155" cy="128" r="3.5"
                fill="#3FB950">
            <animate attributeName="opacity"
                     values="0.35;1;0.35"
                     dur="2.5s"
                     begin="0.75s"
                     repeatCount="indefinite"/>
        </circle>
        

        <circle cx="195" cy="143" r="3.5"
                fill="#3FB950">
            <animate attributeName="opacity"
                     values="0.35;1;0.35"
                     dur="2.5s"
                     begin="1.0s"
                     repeatCount="indefinite"/>
        </circle>
        

        <circle cx="235" cy="124" r="3.5"
                fill="#3FB950">
            <animate attributeName="opacity"
                     values="0.35;1;0.35"
                     dur="2.5s"
                     begin="1.25s"
                     repeatCount="indefinite"/>
        </circle>
        

        <circle cx="275" cy="139" r="3.5"
                fill="#3FB950">
            <animate attributeName="opacity"
                     values="0.35;1;0.35"
                     dur="2.5s"
                     begin="1.5s"
                     repeatCount="indefinite"/>
        </circle>
        

    </svg>
    """

destino = Path(__file__).with_name("formation-card.svg")
destino.write_bytes(SVG.replace("\n", "\r\n").encode("utf-8"))
print("Gerado:", destino)
