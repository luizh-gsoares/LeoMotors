#!/usr/bin/env python3
"""
Gerador estatico de paginas da Leo Motors (Centro Automotivo).
Gera paginas individuais de servicos, institucionais, campanhas, legais, 404 e sitemap.xml.
Uso: python scripts/build_pages.py
"""

from __future__ import annotations
import argparse
import html
import json
import os
import pathlib
import re
import shutil
import struct
import time
from urllib.parse import quote

DEFAULT_SITE_BASE = "https://luizh-gsoares.github.io/LeoMotors"
SITE_BASE = DEFAULT_SITE_BASE
SRC_DIR = pathlib.Path("src")
OUT_DIR = pathlib.Path("dist")
ASSET_VER = "20261221e"
_DIM_CACHE: dict[str, tuple[int, int]] = {}


def _read_jpeg_dims(data: bytes) -> tuple[int, int] | None:
    if len(data) < 4 or data[0:2] != b"\xff\xd8":
        return None
    i = 2
    n = len(data)
    while i + 9 < n:
        if data[i] != 0xFF:
            i += 1
            continue
        while i < n and data[i] == 0xFF:
            i += 1
        if i >= n:
            break
        marker = data[i]
        i += 1
        if marker in (0xD8, 0xD9, 0x01) or (0xD0 <= marker <= 0xD7):
            continue
        if i + 2 > n:
            break
        seg_len = struct.unpack(">H", data[i : i + 2])[0]
        if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
            if i + 7 <= n:
                h, w = struct.unpack(">HH", data[i + 3 : i + 7])
                return (w, h)
            break
        i += seg_len
    return None


def _read_png_dims(data: bytes) -> tuple[int, int] | None:
    if len(data) >= 24 and data[:8] == b"\x89PNG\r\n\x1a\n":
        w, h = struct.unpack(">II", data[16:24])
        return (w, h)
    return None


def get_img_dims(rel_path: str) -> tuple[int, int] | None:
    if rel_path in _DIM_CACHE:
        return _DIM_CACHE[rel_path]
    p = SRC_DIR / rel_path
    if not p.is_file():
        p = pathlib.Path(rel_path)
    if p.is_file():
        data = p.read_bytes()
        dims = _read_jpeg_dims(data) or _read_png_dims(data)
        if dims:
            _DIM_CACHE[rel_path] = dims
            return dims
    return None

BUSINESS = {
    "name": "Leo Motors - Centro Automotivo",
    "short": "LEOMOTORS",
    "legal": "Leo Motors Ltda.",
    "cnpj": "05.118.017/0001-61",
    "phone_display": "(61) 98412-2993",
    "phone_e164": "+5561984122993",
    "phone_wa": "5561984122993",
    "address": "SIA Trecho 14, Lote 05 (estacionamento da Havan), Brasília - DF, CEP 71200-100",
    "address_short": "SIA Trecho 14, Lote 05 (estacionamento da Havan), Brasília - DF",
    "hours": "Segunda a Sexta, das 08h às 18h",
    "hours_closed": "Sábados e domingos: fechado",
    "lat": -15.7901933,
    "lng": -47.9454933,
    "maps_url": "https://www.google.com/maps/place/Leo+Motors+Nacionais+e+Importados/@-15.7901933,-47.9454933,17z/data=!3m1!4b1!4m6!3m5!1s0x935a3053cc12a759:0x2142bc7594135c62!8m2!3d-15.7901933!4d-47.9454933!16s%2Fg%2F11b6hqw8qw",
    "waze_url": "https://waze.com/ul?ll=-15.7901933,-47.9454933&navigate=yes",
    "instagram_url": "https://www.instagram.com/leomotors.df/",
    "map_embed": "https://www.google.com/maps/embed?pb=!1m18!1m12!1m3!1d3839.2!2d-47.9454933!3d-15.7901933!2m3!1f0!2f0!3f0!3m2!1i1024!2i768!4f13.1!3m3!1m2!1s0x935a3053cc12a759%3A0x2142bc7594135c62!2sLeo%20Motors%20Nacionais%20e%20Importados!5e0!3m2!1spt-BR!2sbr!4v1700000000000!5m2!1spt-BR!2sbr",
}

WA_SVG = (
    '<svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">'
    '<path d="M20.52 3.48A11.86 11.86 0 0 0 12.06 0C5.46 0 .1 5.36.1 11.96c0 2.1.55 4.16 1.6 5.97L0 24l6.26-1.64'
    'a11.9 11.9 0 0 0 5.8 1.48h.01c6.6 0 11.96-5.36 11.96-11.96 0-3.2-1.24-6.2-3.51-8.4zm-8.46 18.34h-.01'
    'a9.9 9.9 0 0 1-5.05-1.38l-.36-.21-3.71.97.99-3.62-.24-.37a9.9 9.9 0 0 1-1.52-5.25c0-5.47 4.45-9.92 9.93-9.92'
    ' 2.65 0 5.14 1.03 7.01 2.91a9.86 9.86 0 0 1 2.9 7.01c0 5.48-4.45 9.93-9.94 9.93zm5.45-7.43c-.3-.15-1.76-.87'
    '-2.03-.97-.27-.1-.47-.15-.67.15-.2.3-.77.97-.94 1.17-.17.2-.35.22-.65.07-.3-.15-1.26-.46-2.4-1.48-.89-.79'
    '-1.49-1.77-1.66-2.07-.17-.3-.02-.46.13-.61.13-.13.3-.35.45-.52.15-.17.2-.3.3-.5.1-.2.05-.37-.02-.52-.08'
    '-.15-.67-1.62-.92-2.22-.24-.58-.49-.5-.67-.51h-.57c-.2 0-.52.08-.8.37-.27.3-1.04 1.02-1.04 2.48 0 1.46 1.07'
    ' 2.88 1.22 3.08.15.2 2.1 3.2 5.08 4.49.71.31 1.26.49 1.69.63.71.23 1.36.2 1.87.12.57-.08 1.76-.72 2.01-1.41'
    '.25-.7.25-1.29.17-1.41-.07-.13-.27-.2-.57-.35z"/></svg>'
)

PHONE_SVG = (
    '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" '
    'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67'
    'A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6'
    'l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"/></svg>'
)

GMAPS_BADGE_SVG = (
    '<span class="btn-gmaps-badge" aria-hidden="true">'
    '<svg width="15" height="15" viewBox="0 0 24 24" fill="none">'
    '<path d="M12 2C8.13 2 5 5.13 5 9c0 4.65 5.38 10.74 6.64 12.11a.48.48 0 0 0 .72 0C13.62 19.74 19 13.65 19 9c0-3.87-3.13-7-7-7z" fill="#EA4335"/>'
    '<path d="M12 2a7 7 0 0 1 7 7c0 2.04-.97 4.28-2.25 6.32L12 9V2z" fill="#4285F4"/>'
    '<path d="M12 9l4.75 6.32C15.17 17.85 13.3 20.1 12.36 21.11a.48.48 0 0 1-.72 0C10.95 20.36 9.57 18.8 8.32 17L12 9z" fill="#34A853"/>'
    '<path d="M5 9c0 2.66 1.54 5.6 3.32 8L12 9H5z" fill="#FBBC05"/>'
    '<circle cx="12" cy="9" r="3" fill="#FFFFFF"/></svg></span>'
)

WAZE_SVG = (
    '<svg class="btn-route-icon" width="20" height="20" viewBox="0 0 24 24" fill="none" aria-hidden="true">'
    '<path d="M12.5 3.5c-4.55 0-8 3.2-8 7.2 0 1.45.45 2.75 1.25 3.8-.55.55-1.35.9-2.25.9-.35 0-.55.4-.35.7'
    ' 1.1 1.6 3.05 2.65 5.3 2.8h6.4c3.35-.75 5.65-3.45 5.65-7.25 0-4.45-3.65-8.15-8-8.15z" '
    'fill="#FFFFFF" stroke="#0F172A" stroke-width="1.6" stroke-linejoin="round"/>'
    '<circle cx="9.2" cy="19.3" r="1.8" fill="#0F172A"/>'
    '<circle cx="15.8" cy="19.3" r="1.8" fill="#0F172A"/>'
    '<circle cx="10.4" cy="10.2" r="1.15" fill="#0F172A"/>'
    '<circle cx="15.2" cy="10.2" r="1.15" fill="#0F172A"/>'
    '<path d="M10.1 13.1c.7 1.05 1.9 1.65 3.2 1.45 1.05-.15 1.9-.7 2.4-1.45" stroke="#0F172A" '
    'stroke-width="1.5" stroke-linecap="round"/></svg>'
)

SERVICES = [
    {
        "slug": "alinhamento-balanceamento",
        "select_label": "Alinhamento e Balanceamento",
        "short_title": "Alinhamento e Balanceamento",
        "h1": "Alinhamento e Balanceamento",
        "h1_accent": "em Brasília",
        "title": "Alinhamento e Balanceamento em Brasília | Leo Motors",
        "meta_desc": "Alinhamento e balanceamento automotivo no SIA em Brasília-DF. Geometria precisa para veículos nacionais e importados na Leo Motors desde 1998.",
        "lead": "Geometria de direção e balanceamento de rodas conforme a especificação de fábrica para veículos nacionais e importados no SIA, Brasília-DF.",
        "img": "assets/photos/services/03-alinhamento-balanceamento.jpg",
        "img_alt": "Veículo em rampa de alinhamento e balanceamento na Leo Motors no SIA em Brasília-DF",
        "wa_msg": "Olá! Acessei o site da Leo Motors e gostaria de informações sobre alinhamento e balanceamento.",
        "what_we_do": [
            "Alinhamento de direção com ajuste de convergência, caster e camber",
            "Balanceamento de rodas para eliminar vibrações no volante e na carroceria",
            "Inspeção visual de pneus, terminais, pivôs e componentes da suspensão antes do ajuste",
            "Orientação técnica sobre rodízio e desgaste irregular dos pneus"
        ],
        "when_needed": [
            "A cada 10.000 km ou conforme recomendação do manual do veículo",
            "Sempre após a troca de pneus ou reparos em suspensão e direção",
            "Quando o volante vibra em determinadas velocidades ou o carro puxa para um lado",
            "Após impactos fortes em buracos, meios-fios ou lombadas"
        ],
        "faqs": [
            ("Com que frequência devo fazer alinhamento e balanceamento?",
             "A recomendação preventiva geral é a cada 10.000 km, na troca de pneus ou sempre que houver manutenção em itens da suspensão ou impacto forte em buracos."),
            ("Vocês atendem veículos nacionais e importados?",
             "Sim. A Leo Motors atua desde 1998 no SIA atendendo veículos nacionais e importados com foco em manutenção técnica e transparente."),
            ("Como faço para agendar o atendimento?",
             "Você pode chamar diretamente no WhatsApp (61) 98412-2993 ou preencher o formulário nesta página para agilizar o atendimento com nossa equipe.")
        ],
        "related": ["freios-suspensao", "revisao-preventiva", "mecanica-geral"],
    },
    {
        "slug": "troca-de-oleo",
        "select_label": "Óleo de Motor e Câmbio",
        "short_title": "Troca de Óleo e Câmbio",
        "h1": "Troca de Óleo e Câmbio",
        "h1_accent": "em Brasília",
        "title": "Troca de Óleo e Câmbio em Brasília | Leo Motors",
        "meta_desc": "Troca de óleo de motor e câmbio automático ou manual no SIA, Brasília-DF. Lubrificantes Mobil, Shell, Repsol e filtros de primeira linha na Leo Motors.",
        "lead": "Lubrificantes sintéticos e semissintéticos na especificação correta da montadora, troca de filtros e manutenção de fluido de câmbio automático e manual no SIA.",
        "img": "assets/photos/services/01-oleo-cambio.jpg",
        "img_alt": "Serviço de troca de óleo de motor e câmbio na Leo Motors em Brasília-DF",
        "wa_msg": "Olá! Acessei o site da Leo Motors e gostaria de informações sobre troca de óleo de motor e câmbio.",
        "what_we_do": [
            "Troca de óleo do motor seguindo viscosidade e norma indicadas pela montadora",
            "Troca de óleo de câmbio automático e manual com avaliação prévia",
            "Substituição de filtros de óleo, ar do motor, combustível e cabine",
            "Conferência de fluidos de arrefecimento, direção e freio"
        ],
        "when_needed": [
            "No intervalo de quilometragem ou tempo indicado no manual do proprietário",
            "Ao comprar um veículo seminovo sem histórico comprovado de revisões",
            "Antes de viagens longas ou uso intenso no trânsito urbano",
            "Quando notar trancos ou atrasos nas trocas de marcha do câmbio"
        ],
        "faqs": [
            ("Quais marcas de lubrificantes e filtros vocês trabalham?",
             "Trabalhamos com fabricantes conceituados do setor automotivo, como Mobil, Shell, Repsol, ACDelco e filtros Fram."),
            ("Vocês fazem troca de óleo de câmbio automático?",
             "Sim. Fazemos avaliação do veículo e orientamos sobre a especificação correta do fluido para câmbio automático e manual."),
            ("Preciso saber qual óleo meu carro usa antes de entrar em contato?",
             "Não. Basta informar o modelo, ano e motorização pelo WhatsApp ou formulário que nossa equipe verifica a especificação adequada.")
        ],
        "related": ["revisao-preventiva", "mecanica-geral", "injecao-escapamentos"],
    },
    {
        "slug": "mecanica-geral",
        "select_label": "Mecânica Geral e Scanner",
        "short_title": "Mecânica Geral e Scanner",
        "h1": "Mecânica Geral e Scanner",
        "h1_accent": "em Brasília",
        "title": "Mecânica Geral e Scanner em Brasília | Leo Motors",
        "meta_desc": "Oficina mecânica no SIA em Brasília-DF para carros nacionais e importados. Diagnóstico por scanner, motor, embreagem, arrefecimento e manutenção completa.",
        "lead": "Manutenção preventiva e corretiva completa com diagnóstico computadorizado por scanner para veículos nacionais e importados no SIA, Brasília-DF.",
        "img": "assets/photos/services/02-mecanica-scanner.jpg",
        "img_alt": "Equipe realizando mecânica geral e diagnóstico automotivo na Leo Motors no SIA",
        "wa_msg": "Olá! Acessei o site da Leo Motors e gostaria de informações sobre mecânica geral e diagnóstico por scanner.",
        "what_we_do": [
            "Diagnóstico computadorizado por scanner multimarcas para leitura de falhas",
            "Manutenção de motor, correia dentada, embreagem e sistema de arrefecimento",
            "Identificação de vazamentos, ruídos anormais e falhas de funcionamento",
            "Atendimento técnico para veículos nacionais, importados e linha 4x4"
        ],
        "when_needed": [
            "Luz de injeção ou alertas acendendo no painel do veículo",
            "Perda de potência, falhas na aceleração ou aumento no consumo",
            "Ruídos incomuns, superaquecimento ou vazamentos sob o carro",
            "Revisão completa de quilometragem para manter a confiabilidade mecânica"
        ],
        "faqs": [
            ("Vocês passam scanner para identificar luz de injeção acesa?",
             "Sim. Realizamos diagnóstico computadorizado por scanner para identificar códigos de falha e analisar o funcionamento real dos sensores antes de propor qualquer troca."),
            ("O orçamento é passado antes da execução do serviço?",
             "Sim. Nossa prioridade desde 1998 é a transparência: explicamos o diagnóstico e o que realmente precisa ser feito antes da execução."),
            ("A oficina atende carros importados?",
             "Sim. A Leo Motors atende veículos nacionais e importados no SIA em Brasília-DF.")
        ],
        "related": ["injecao-escapamentos", "revisao-preventiva", "freios-suspensao"],
    },
    {
        "slug": "freios-suspensao",
        "select_label": "Freios e Suspensão",
        "short_title": "Freios e Suspensão",
        "h1": "Freios e Suspensão",
        "h1_accent": "em Brasília",
        "title": "Freios e Suspensão em Brasília | Leo Motors",
        "meta_desc": "Manutenção de freios e suspensão no SIA em Brasília-DF. Discos, pastilhas, amortecedores e peças Cofap, Monroe, TRW, Fremax e Fras-le na Leo Motors.",
        "lead": "Inspeção rigorosa e manutenção completa dos sistemas de frenagem e suspensão com peças de fabricantes conceituados para sua segurança no trânsito.",
        "img": "assets/photos/services/04-freios-suspensao.jpg",
        "img_alt": "Manutenção de freios e suspensão automotiva na Leo Motors em Brasília-DF",
        "wa_msg": "Olá! Acessei o site da Leo Motors e gostaria de informações sobre freios e suspensão.",
        "what_we_do": [
            "Troca e avaliação de discos, pastilhas, tambores, pinças e fluido de freio",
            "Substituição de amortecedores, molas, buchas, batentes, pivôs e terminais",
            "Diagnóstico de barulhos na suspensão, folgas e instabilidade em curvas",
            "Utilização de marcas consagradas como Cofap, Monroe, TRW, Fremax, Cobreq e Fras-le"
        ],
        "when_needed": [
            "Ruídos agudos ou metálicos ao frear",
            "Pedal de freio baixo, duro, pulsando ou cedendo",
            "Batidas secas em pisos irregulares ou balanço excessivo da carroceria",
            "Luz de alerta de freio ou ABS acesa no painel"
        ],
        "faqs": [
            ("Quais sinais indicam que preciso revisar os freios?",
             "Barulhos ao pisar no pedal, trepidação na frenagem, pedal mais baixo ou borrachudo e aumento da distância de parada são sinais para revisão imediata."),
            ("Após mexer na suspensão preciso alinhar o carro?",
             "Na maioria das trocas de componentes de suspensão e direção, o alinhamento é recomendado para garantir estabilidade e preservar os pneus."),
            ("Vocês usam peças de boa procedência?",
             "Sim. Trabalhamos com marcas reconhecidas no mercado como Cofap, Monroe, TRW, Axios, Fremax, Varga, Cobreq e Fras-le.")
        ],
        "related": ["alinhamento-balanceamento", "revisao-preventiva", "mecanica-geral"],
    },
    {
        "slug": "ar-condicionado",
        "select_label": "Ar-Condicionado Automotivo",
        "short_title": "Ar-Condicionado Automotivo",
        "h1": "Ar-Condicionado Automotivo",
        "h1_accent": "em Brasília",
        "title": "Ar-Condicionado Automotivo em Brasília | Leo Motors",
        "meta_desc": "Manutenção e higienização de ar-condicionado automotivo no SIA em Brasília-DF. Troca de filtro de cabine, recarga de gás e revisão na Leo Motors.",
        "lead": "Higienização, troca de filtro de cabine, verificação de vazamentos e manutenção do sistema de climatização para conforto e ar limpo no seu veículo.",
        "img": "assets/photos/services/05-ar-eletrica-vidros.jpg",
        "img_alt": "Manutenção de ar-condicionado automotivo na Leo Motors em Brasília-DF",
        "wa_msg": "Olá! Acessei o site da Leo Motors e gostaria de informações sobre ar-condicionado automotivo.",
        "what_we_do": [
            "Troca do filtro de cabine e higienização do sistema de ventilação",
            "Recarga de gás refrigerante com teste de estanqueidade e vazamentos",
            "Avaliação de compressor, condensador, válvulas e mangueiras",
            "Eliminação de odores desagradáveis no interior do veículo"
        ],
        "when_needed": [
            "Higienização e filtro de cabine recomendados a cada 7.000 km ou 6 meses",
            "Ar-condicionado demorando a gelar ou soprando ar fraco",
            "Mau cheiro ao ligar a ventilação ou embaçamento excessivo dos vidros",
            "Ruídos anormais quando o compressor é acionado"
        ],
        "faqs": [
            ("Quando devo trocar o filtro de cabine do ar-condicionado?",
             "A recomendação preventiva é verificar a cada 7.000 km ou a cada 6 meses, especialmente em períodos secos ou de muita poeira em Brasília."),
            ("Se o ar parou de gelar, é sempre falta de gás?",
             "Nem sempre. Pode haver vazamento, problema elétrico, filtro obstruído ou falha no compressor. Fazemos a avaliação antes de indicar o reparo."),
            ("Como agendar a revisão do ar-condicionado?",
             "Chame nossa equipe no WhatsApp (61) 98412-2993 ou preencha o formulário nesta página.")
        ],
        "related": ["revisao-preventiva", "eletrica-baterias", "funilaria-pintura"],
    },
    {
        "slug": "funilaria-pintura",
        "select_label": "Funilaria, Pintura e Polimento de Vidros",
        "short_title": "Funilaria, Pintura e Vidros",
        "h1": "Funilaria, Pintura e Vidros",
        "h1_accent": "em Brasília",
        "title": "Funilaria, Pintura e Polimento de Vidros em Brasília | Leo Motors",
        "meta_desc": "Funilaria, lanternagem, pintura automotiva, polimento técnico 3M e polimento de para-brisa no SIA em Brasília-DF. Atendimento na Leo Motors.",
        "lead": "Recuperação de lataria, pintura com acerto de cor, polimento técnico com linha 3M e polimento de para-brisa para devolver o acabamento do seu carro.",
        "img": "assets/photos/services/06-funilaria-pintura.jpg",
        "img_alt": "Técnico executando polimento e acabamento automotivo na Leo Motors no SIA",
        "wa_msg": "Olá! Acessei o site da Leo Motors e gostaria de informações sobre funilaria, pintura e polimento de vidros.",
        "what_we_do": [
            "Funilaria, lanternagem, recuperação de para-choques e pintura automotiva",
            "Polimento técnico e revitalização de faróis utilizando linha profissional 3M",
            "Polimento de para-brisa para remoção de riscos superficiais e marcas de palheta",
            "Avaliação presencial do dano para indicar a solução mais adequada"
        ],
        "when_needed": [
            "Pequenos amassados, arranhões profundos ou danos em para-choques",
            "Pintura queimada, sem brilho ou com marcas de uso",
            "Faróis opacos que reduzem a visibilidade noturna",
            "Para-brisa riscado por palhetas ressecadas prejudicando a visão contra a luz"
        ],
        "faqs": [
            ("Como funciona o orçamento para funilaria e pintura?",
             "Você pode enviar fotos iniciais pelo WhatsApp para orientação, e fazemos a avaliação técnica presencial na oficina no SIA para confirmar o serviço exato."),
            ("O polimento de para-brisa resolve qualquer risco?",
             "Riscos superficiais e marcas de palheta costumam ter ótima melhora com polimento técnico. Riscos muito profundos ou trincas exigem avaliação presencial."),
            ("Vocês fazem revitalização de faróis?",
             "Sim. Realizamos polimento técnico e revitalização de faróis com linha profissional 3M.")
        ],
        "related": ["ar-condicionado", "revisao-preventiva", "mecanica-geral"],
    },
    {
        "slug": "eletrica-baterias",
        "select_label": "Elétrica e Baterias",
        "short_title": "Elétrica e Baterias",
        "h1": "Elétrica Automotiva e Baterias",
        "h1_accent": "em Brasília",
        "title": "Elétrica Automotiva e Baterias em Brasília | Leo Motors",
        "meta_desc": "Elétrica automotiva e baterias Heliar, Bosch, ACDelco e Prestolite no SIA em Brasília-DF. Teste de alternador, partida e revisão elétrica na Leo Motors.",
        "lead": "Diagnóstico elétrico preciso, teste de alternador e partida, e baterias de fabricantes reconhecidos para manter o sistema elétrico do seu carro confiável.",
        "img": "assets/photos/services/07-eletrica-baterias.jpg",
        "img_alt": "Serviço de elétrica automotiva e baterias na Leo Motors em Brasília-DF",
        "wa_msg": "Olá! Acessei o site da Leo Motors e gostaria de informações sobre elétrica automotiva e baterias.",
        "what_we_do": [
            "Teste de bateria, alternador, fuga de corrente e motor de partida",
            "Substituição de baterias de marcas como Heliar, Bosch, ACDelco e Prestolite",
            "Revisão de chicotes, fusíveis, vidros elétricos e travas",
            "Manutenção de faróis, lanternas e iluminação automotiva"
        ],
        "when_needed": [
            "Dificuldade ou lentidão ao dar partida no motor",
            "Luz da bateria acesa no painel ou oscilação nas luzes do veículo",
            "Falhas em vidros elétricos, travas ou iluminação",
            "Bateria com vários anos de uso antes de viagens ou períodos frios"
        ],
        "faqs": [
            ("Vocês testam a bateria antes de recomendar a troca?",
             "Sim. Verificamos a condição da bateria e o sistema de carga do alternador para confirmar se o problema está realmente na bateria."),
            ("Quais marcas de bateria vocês trabalham?",
             "Trabalhamos com marcas consagradas como Heliar, Bosch, ACDelco e Prestolite, respeitando a amperagem especificada para cada veículo."),
            ("Vocês atendem problemas em faróis e iluminação?",
             "Sim. Revisamos lâmpadas, soquetes, chicotes e funcionamento geral da iluminação automotiva.")
        ],
        "related": ["mecanica-geral", "ar-condicionado", "revisao-preventiva"],
    },
    {
        "slug": "injecao-escapamentos",
        "select_label": "Injeção Eletrônica e Escapamentos",
        "short_title": "Injeção e Escapamentos",
        "h1": "Injeção Eletrônica e Escapamentos",
        "h1_accent": "em Brasília",
        "title": "Injeção Eletrônica e Escapamentos em Brasília | Leo Motors",
        "meta_desc": "Injeção eletrônica, limpeza de bicos, velas NGK e escapamentos Mastra no SIA em Brasília-DF. Desempenho e economia para nacionais e importados na Leo Motors.",
        "lead": "Diagnóstico de injeção eletrônica, velas, sensores e revisão completa de escapamentos para manter seu motor econômico, regulado e silencioso.",
        "img": "assets/photos/services/08-injecao-escapamento.jpg",
        "img_alt": "Sistema de escapamento e injeção eletrônica automotiva na Leo Motors",
        "wa_msg": "Olá! Acessei o site da Leo Motors e gostaria de informações sobre injeção eletrônica e escapamentos.",
        "what_we_do": [
            "Diagnóstico de injeção eletrônica, limpeza de bicos e corpo de borboleta (TBI)",
            "Troca de velas NGK, cabos, bobinas e sensores como sonda lambda",
            "Revisão e troca de escapamento completo, silencioso, ponteiras e coxins (Mastra)",
            "Avaliação de catalisador e coletores de escape"
        ],
        "when_needed": [
            "Aumento repentino no consumo de combustível ou marcha lenta irregular",
            "Engasgos na aceleração ou dificuldade para ligar o carro",
            "Luz de injeção acesa no painel",
            "Ruído forte vindo debaixo do carro ou cheiro de gases de escape"
        ],
        "faqs": [
            ("Quando vale a pena revisar a injeção eletrônica?",
             "Sempre que houver aumento de consumo, falhas na aceleração, luz de injeção no painel ou como manutenção preventiva conforme a quilometragem do veículo."),
            ("Vocês fazem troca de escapamento completo e silencioso?",
             "Sim. Avaliamos todo o conjunto de escapamento, coxins, silencioso e catalisador utilizando marcas confiáveis como Mastra."),
            ("Atendem carros flex, gasolina e importados?",
             "Sim. Nossa equipe atende veículos nacionais e importados no SIA em Brasília-DF.")
        ],
        "related": ["mecanica-geral", "troca-de-oleo", "revisao-preventiva"],
    },
    {
        "slug": "revisao-preventiva",
        "select_label": "Revisão Preventiva / Pré-Viagem",
        "short_title": "Revisão Preventiva",
        "h1": "Revisão Preventiva e Pré-Viagem",
        "h1_accent": "em Brasília",
        "title": "Revisão Preventiva e Pré-Viagem em Brasília | Leo Motors",
        "meta_desc": "Revisão preventiva e check-up pré-viagem no SIA em Brasília-DF. Correias Dayco, fluidos, filtros, freios e suspensão para nacionais e importados na Leo Motors.",
        "lead": "Check-up completo antes de pegar a estrada ou na quilometragem programada para evitar imprevistos mecânicos e dirigir com tranquilidade.",
        "img": "assets/photos/services/09-revisao-preventiva.jpg",
        "img_alt": "Inspeção de motor durante revisão preventiva na Leo Motors em Brasília-DF",
        "wa_msg": "Olá! Acessei o site da Leo Motors e gostaria de informações sobre revisão preventiva.",
        "what_we_do": [
            "Verificação geral de segurança para viagens e revisões de quilometragem",
            "Inspeção de correia dentada (Dayco), correia de acessórios e tensores",
            "Conferência do sistema de arrefecimento, mangueiras, fluidos e filtros",
            "Avaliação de freios, suspensão, direção, bateria e iluminação"
        ],
        "when_needed": [
            "Antes de viagens rodoviárias com a família",
            "A cada revisão programada de quilometragem do fabricante",
            "Logo após adquirir um carro usado para zerar o histórico de manutenção",
            "Quando o veículo ficou muito tempo sem passar por inspeção técnica"
        ],
        "faqs": [
            ("O que é verificado em uma revisão preventiva?",
             "Avaliamos fluidos, filtros, correias, sistema de arrefecimento, freios, suspensão, direção, bateria e iluminação, informando com clareza o que está bom e o que precisa de atenção."),
            ("Vocês trocam peças sem consultar o cliente?",
             "Não. Apresentamos o diagnóstico e o orçamento primeiro para você decidir e aprovar cada item com total transparência."),
            ("Qual o horário de atendimento no SIA?",
             "Atendemos de segunda a sexta-feira, das 08h às 18h, no SIA Trecho 14, Lote 05 (estacionamento da Havan).")
        ],
        "related": ["troca-de-oleo", "freios-suspensao", "alinhamento-balanceamento"],
    },
]

SERVICE_BY_SLUG = {s["slug"]: s for s in SERVICES}

CAMPAIGNS = [
    {
        "slug": "alinhamento",
        "service_slug": "alinhamento-balanceamento",
        "select_label": "Alinhamento e Balanceamento",
        "title": "Alinhamento e Balanceamento no SIA | Leo Motors Brasília",
        "meta_desc": "Agende alinhamento e balanceamento no SIA, Brasília-DF. Atendimento direto pelo WhatsApp na Leo Motors (estacionamento da Havan), desde 1998.",
        "eyebrow": "Atendimento no SIA • Brasília-DF",
        "h1": "Alinhamento e Balanceamento",
        "h1_accent": "com Precisão no SIA",
        "lead": "Volante vibrando, carro puxando ou troca recente de pneus? Faça o alinhamento e balanceamento na Leo Motors, oficina de confiança em Brasília desde 1998.",
        "img": "assets/photos/services/03-alinhamento-balanceamento.jpg",
        "img_alt": "Alinhamento e balanceamento de precisão na Leo Motors no SIA",
        "wa_msg": "Olá! Vi a página de alinhamento e balanceamento da Leo Motors e gostaria de agendar um atendimento.",
        "symptoms_title": "Sinais de que seu carro precisa de alinhamento ou balanceamento",
        "symptoms": [
            "Volante tremendo ou vibrando em velocidades de rodovia",
            "Veículo puxando para a esquerda ou direita em pistas retas",
            "Desgaste irregular nas bordas dos pneus",
            "Troca recente de pneus, amortecedores ou componentes de suspensão",
            "Mais de 10.000 km rodados desde o último alinhamento"
        ],
        "faqs": SERVICE_BY_SLUG["alinhamento-balanceamento"]["faqs"],
    },
    {
        "slug": "manutencao-preventiva",
        "service_slug": "revisao-preventiva",
        "select_label": "Revisão Preventiva / Pré-Viagem",
        "title": "Revisão Preventiva e Manutenção no SIA | Leo Motors Brasília",
        "meta_desc": "Faça sua revisão preventiva e pré-viagem na Leo Motors no SIA, Brasília-DF. Transparência, diagnóstico técnico e atendimento rápido pelo WhatsApp.",
        "eyebrow": "Nacionais e Importados • Desde 1998",
        "h1": "Revisão Preventiva",
        "h1_accent": "Sem Surpresas no SIA",
        "lead": "Vai viajar ou chegou a hora da revisão do seu carro? Conte com uma oficina transparente em Brasília que explica exatamente o que seu veículo precisa.",
        "img": "assets/photos/services/09-revisao-preventiva.jpg",
        "img_alt": "Revisão preventiva e inspeção de motor na Leo Motors em Brasília-DF",
        "wa_msg": "Olá! Vi a página de revisão preventiva da Leo Motors e gostaria de agendar uma avaliação.",
        "symptoms_title": "O que avaliamos na revisão preventiva",
        "symptoms": [
            "Óleo do motor, filtros e fluidos (arrefecimento, freio e direção)",
            "Sistema de freios: pastilhas, discos e resposta do pedal",
            "Suspensão, direção, pneus e necessidade de alinhamento",
            "Correia dentada, correia de acessórios, bateria e iluminação",
            "Leitura preventiva por scanner quando houver alertas no painel"
        ],
        "faqs": SERVICE_BY_SLUG["revisao-preventiva"]["faqs"],
    },
]


def esc(text: str) -> str:
    return html.escape(text, quote=True)


def wa_url(msg: str) -> str:
    return f"https://wa.me/{BUSINESS['phone_wa']}?text={quote(msg)}"


def picture_tag(root: str, jpg_rel: str, alt: str, css_class: str = "", eager: bool = False) -> str:
    webp_rel = jpg_rel[:-4] + ".webp" if jpg_rel.endswith(".jpg") else jpg_rel
    cls_attr = f' class="{css_class}"' if css_class else ""
    load_attr = ' fetchpriority="high" decoding="async"' if eager else ' loading="lazy" decoding="async"'
    dims = get_img_dims(jpg_rel)
    dim_attr = f' width="{dims[0]}" height="{dims[1]}"' if dims else ""
    return (
        f"<picture>"
        f'<source srcset="{root}{webp_rel}" type="image/webp" />'
        f'<img{cls_attr} src="{root}{jpg_rel}" alt="{esc(alt)}"{dim_attr}{load_attr} />'
        f"</picture>"
    )


def business_jsonld() -> dict:
    return {
        "@type": "AutoRepair",
        "@id": f"{SITE_BASE}/#business",
        "name": BUSINESS["name"],
        "legalName": BUSINESS["legal"],
        "url": f"{SITE_BASE}/",
        "image": f"{SITE_BASE}/assets/photos/site/fachada-leomotors-noite-hd.jpg",
        "logo": f"{SITE_BASE}/assets/logos/logo-atual.png",
        "telephone": "+55-61-98412-2993",
        "foundingDate": "1998",
        "address": {
            "@type": "PostalAddress",
            "streetAddress": "SIA Trecho 14, Lote 05 (estacionamento da Havan)",
            "addressLocality": "Brasília",
            "addressRegion": "DF",
            "postalCode": "71200-100",
            "addressCountry": "BR",
        },
        "geo": {
            "@type": "GeoCoordinates",
            "latitude": BUSINESS["lat"],
            "longitude": BUSINESS["lng"],
        },
        "openingHoursSpecification": [
            {
                "@type": "OpeningHoursSpecification",
                "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
                "opens": "08:00",
                "closes": "18:00",
            }
        ],
        "sameAs": [BUSINESS["instagram_url"]],
    }


def breadcrumb_jsonld(items: list[tuple[str, str]]) -> dict:
    elements = []
    for idx, (name, url) in enumerate(items, 1):
        elements.append(
            {
                "@type": "ListItem",
                "position": idx,
                "name": name,
                "item": url,
            }
        )
    return {
        "@type": "BreadcrumbList",
        "itemListElement": elements,
    }


def render_header(root: str, active: str = "", campaign_mode: bool = False, wa_msg: str = "") -> str:
    msg = wa_msg or "Olá! Acessei o site da Leo Motors e gostaria de agendar um atendimento."
    if campaign_mode:
        return f"""
  <header class="site-header site-header-dark" id="siteHeader">
    <div class="container navbar-inner">
      <a href="{root}" class="brand-logo" aria-label="LeoMotors Início">
        <img src="{root}assets/logos/logo-branca.png" alt="Logo Oficial LEOMOTORS Centro Automotivo" width="174" height="46" />
      </a>
      <span class="campaign-header-note">SIA, Brasília-DF &bull; Desde 1998</span>
      <div class="nav-cta-group">
        <a href="tel:{BUSINESS['phone_e164']}" class="btn btn-outline-light btn-pill btn-sm" data-track-phone="header">
          {PHONE_SVG}
          {BUSINESS['phone_display']}
        </a>
        <a href="{wa_url(msg)}" target="_blank" rel="noopener noreferrer" class="btn btn-whatsapp btn-pill btn-sm" data-track-wa="header" data-wa-message="{esc(msg)}">
          {WA_SVG}
          Falar no WhatsApp
        </a>
      </div>
    </div>
  </header>"""

    nav_items = [
        ("inicio", f"{root}", "Início"),
        ("servicos", f"{root}servicos/", "Serviços"),
        ("historia", f"{root}historia/", "História"),
        ("estrutura", f"{root}estrutura/", "Estrutura"),
        ("avaliacoes", f"{root}#avaliacoes", "Avaliações"),
        ("contato", f"{root}contato/", "Contato"),
    ]
    nav_lis = "\n".join(
        f'          <li><a href="{href}"{" class=\"active\"" if key == active else ""}>{label}</a></li>'
        for key, href, label in nav_items
    )
    mob_lis = "\n".join(
        f'        <li><a href="{href}">{label}</a></li>'
        for _, href, label in nav_items
    )
    return f"""
  <header class="site-header site-header-dark" id="siteHeader">
    <div class="container navbar-inner">
      <a href="{root}" class="brand-logo" aria-label="LeoMotors Início">
        <img src="{root}assets/logos/logo-branca.png" alt="Logo Oficial LEOMOTORS Centro Automotivo" width="174" height="46" />
      </a>
      <nav aria-label="Navegação principal">
        <ul class="nav-links">
{nav_lis}
        </ul>
      </nav>
      <div class="nav-cta-group">
        <a href="tel:{BUSINESS['phone_e164']}" class="btn btn-outline-light btn-pill btn-sm" data-track-phone="header">
          {PHONE_SVG}
          {BUSINESS['phone_display']}
        </a>
        <a href="{wa_url(msg)}" target="_blank" rel="noopener noreferrer" class="btn btn-whatsapp btn-pill btn-sm" data-track-wa="header" data-wa-message="{esc(msg)}">
          {WA_SVG}
          Agendar no WhatsApp
        </a>
      </div>
      <button class="nav-toggle" id="navToggle" aria-label="Abrir menu" aria-expanded="false">
        <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2">
          <line x1="3" y1="6" x2="21" y2="6" /><line x1="3" y1="12" x2="21" y2="12" /><line x1="3" y1="18" x2="21" y2="18" />
        </svg>
      </button>
    </div>
  </header>

  <div class="mobile-drawer" id="mobileDrawer" aria-hidden="true">
    <div class="mobile-drawer-panel">
      <div class="mobile-drawer-head">
        <img src="{root}assets/logos/logo-branca.png" alt="LEOMOTORS" />
        <button id="navClose" class="drawer-close-btn" aria-label="Fechar menu">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" aria-hidden="true">
            <line x1="18" y1="6" x2="6" y2="18" /><line x1="6" y1="6" x2="18" y2="18" />
          </svg>
        </button>
      </div>
      <ul class="mobile-nav-list">
{mob_lis}
      </ul>
      <a href="{wa_url(msg)}" target="_blank" rel="noopener noreferrer" class="btn btn-whatsapp" style="width:100%;" data-track-wa="mobile_drawer" data-wa-message="{esc(msg)}">
        {WA_SVG}
        Falar no WhatsApp
      </a>
    </div>
  </div>"""


def render_footer(root: str, wa_msg: str = "") -> str:
    msg = wa_msg or "Olá! Acessei o site da Leo Motors e gostaria de solicitar um atendimento."
    return f"""
  <footer class="site-footer">
    <div class="container">
      <div class="footer-grid">
        <div>
          <a href="{root}" class="footer-logo-dark" aria-label="LeoMotors Início">
            <img src="{root}assets/logos/logo-branca.png" alt="LEOMOTORS" width="174" height="46" />
          </a>
          <p style="font-size:0.9rem;max-width:340px;margin-bottom:12px;">
            Centro automotivo especializado em veículos nacionais e importados em Brasília-DF desde 1998. Qualidade e transparência ao seu alcance.
          </p>
          <p style="font-family:var(--font-mono);font-size:0.78rem;color:#94A3B8;">
            {BUSINESS['legal']} &bull; CNPJ: {BUSINESS['cnpj']}
          </p>
        </div>

        <div class="footer-col">
          <h4>Navegação</h4>
          <ul class="footer-links">
            <li><a href="{root}">Início</a></li>
            <li><a href="{root}servicos/">Todos os Serviços</a></li>
            <li><a href="{root}historia/">Nossa História</a></li>
            <li><a href="{root}estrutura/">Nossa Estrutura</a></li>
            <li><a href="{root}#avaliacoes">Avaliações</a></li>
            <li><a href="{root}contato/">Contato</a></li>
          </ul>
        </div>

        <div class="footer-col">
          <h4>Contato SIA</h4>
          <ul class="footer-links">
            <li><a href="tel:{BUSINESS['phone_e164']}" data-track-phone="footer">Ligar: {BUSINESS['phone_display']}</a></li>
            <li><a href="{wa_url(msg)}" target="_blank" rel="noopener noreferrer" data-track-wa="footer" data-wa-message="{esc(msg)}">WhatsApp: {BUSINESS['phone_display']}</a></li>
            <li>Seg a Sex: 08h às 18h</li>
          </ul>
        </div>

        <div class="footer-col">
          <h4>Localização &amp; Rota</h4>
          <p style="font-size:0.88rem;margin-bottom:14px;">
            {BUSINESS['address_short']}.<br />
            {BUSINESS['hours']}.
          </p>
          <div class="route-btn-group">
            <a href="{BUSINESS['maps_url']}" target="_blank" rel="noopener noreferrer" class="btn btn-gmaps btn-sm" data-track-maps="footer">
              {GMAPS_BADGE_SVG}
              Abrir no Google Maps
            </a>
            <a href="{BUSINESS['waze_url']}" target="_blank" rel="noopener noreferrer" class="btn btn-waze btn-sm" data-track-maps="footer">
              {WAZE_SVG}
              Abrir no Waze
            </a>
          </div>
        </div>
      </div>

      <div class="footer-bottom">
        <span>&copy; <span data-current-year>2026</span> LEOMOTORS | Centro Automotivo. Todos os direitos reservados.</span>
        <div class="footer-legal-links">
          <a href="{root}privacidade/">Política de Privacidade</a>
          <a href="{root}cookies/">Política de Cookies</a>
          <button type="button" class="footer-consent-btn" data-open-consent>Preferências de Cookies</button>
        </div>
      </div>
    </div>
  </footer>

  <a href="{wa_url(msg)}" target="_blank" rel="noopener noreferrer" class="whatsapp-fab" aria-label="Conversar no WhatsApp da LeoMotors" data-track-wa="floating_fab" data-wa-message="{esc(msg)}">
    {WA_SVG}
    <span>WhatsApp</span>
  </a>

  <div class="mobile-sticky-bar" aria-label="Contato rápido">
    <a href="tel:{BUSINESS['phone_e164']}" class="btn btn-outline-light" data-track-phone="mobile_bar">
      {PHONE_SVG}
      Ligar
    </a>
    <a href="{wa_url(msg)}" target="_blank" rel="noopener noreferrer" class="btn btn-whatsapp" data-track-wa="mobile_bar" data-wa-message="{esc(msg)}">
      {WA_SVG}
      WhatsApp
    </a>
  </div>

  <div class="toast" id="toast" role="status" aria-live="polite"></div>"""


def render_quote_form(preselected: str = "", form_location: str = "service_page") -> str:
    options = [
        "Óleo de Motor e Câmbio",
        "Mecânica Geral e Scanner",
        "Alinhamento e Balanceamento",
        "Freios e Suspensão",
        "Ar-Condicionado Automotivo",
        "Funilaria, Pintura e Polimento de Vidros",
        "Elétrica e Baterias",
        "Injeção Eletrônica e Escapamentos",
        "Revisão Preventiva / Pré-Viagem",
        "Outro serviço",
    ]
    opts_html = ['<option value="">Selecione...</option>']
    for opt in options:
        sel = " selected" if opt == preselected else ""
        opts_html.append(f"<option{sel}>{esc(opt)}</option>")

    return f"""
          <form id="quoteForm" data-form-location="{esc(form_location)}" novalidate>
            <div class="form-grid">
              <div class="form-group">
                <label for="nome">Seu nome *</label>
                <input id="nome" name="nome" type="text" class="form-control" placeholder="Ex.: Carlos Eduardo" required />
              </div>
              <div class="form-group">
                <label for="telefone">Telefone / WhatsApp *</label>
                <input id="telefone" name="telefone" type="tel" class="form-control" placeholder="(61) 99999-9999" required />
              </div>
              <div class="form-group">
                <label for="veiculo">Veículo / Ano (opcional)</label>
                <input id="veiculo" name="veiculo" type="text" class="form-control" placeholder="Ex.: Honda Civic 2021" />
              </div>
              <div class="form-group">
                <label for="servico">Serviço desejado *</label>
                <select id="servico" name="servico" class="form-control" required>
                  {"".join(opts_html)}
                </select>
              </div>
              <div class="form-group full">
                <label for="mensagem">Detalhes ou sintomas (opcional)</label>
                <textarea id="mensagem" name="mensagem" class="form-control" placeholder="Conte brevemente o que você notou no veículo ou o melhor horário para atendimento..."></textarea>
              </div>
            </div>
            <div class="form-actions">
              <button type="submit" class="btn btn-whatsapp" style="width:100%;">
                {WA_SVG}
                Enviar via WhatsApp
              </button>
            </div>
            <p class="form-disclaimer">
              Ao clicar, abriremos o WhatsApp com sua mensagem preenchida. O envio depende da sua confirmação no aplicativo e nenhum dado digitado é armazenado pelo site.
            </p>
            <div id="formFeedback" class="form-feedback" role="status" aria-live="polite"></div>
          </form>"""


def render_location_and_form_section(preselected: str = "", form_location: str = "service_page") -> str:
    return f"""
  <section id="contato" class="section">
    <div class="container">
      <div class="contact-header-center">
        <div class="section-header section-header-lined proof-lined-header">
          <h2 class="section-title">Solicite Atendimento no SIA</h2>
        </div>
        <p class="section-lead">
          Visite nossa oficina no estacionamento da Havan no SIA ou envie os dados abaixo para continuar o atendimento direto pelo WhatsApp.
        </p>
      </div>
      <div class="contact-grid">
        <div class="contact-card">
          <div class="contact-info-list">
            <div class="contact-info-item">
              <div class="contact-icon-box">
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"/><circle cx="12" cy="10" r="3"/></svg>
              </div>
              <div>
                <strong>Endereço</strong>
                <p>{BUSINESS['address']}</p>
              </div>
            </div>
            <div class="contact-info-item">
              <div class="contact-icon-box">{PHONE_SVG}</div>
              <div>
                <strong>Telefone &amp; WhatsApp</strong>
                <p class="contact-inline-links">
                  <a href="tel:{BUSINESS['phone_e164']}" class="contact-link-strong" data-track-phone="contact_card">{BUSINESS['phone_display']}</a>
                  <span aria-hidden="true">&bull;</span>
                  <a href="{wa_url('Olá! Acessei o site da Leo Motors e gostaria de tirar uma dúvida.')}" target="_blank" rel="noopener noreferrer" class="contact-wa-link" data-track-wa="contact_card" data-wa-message="Olá! Acessei o site da Leo Motors e gostaria de tirar uma dúvida.">Chamar no WhatsApp</a>
                </p>
              </div>
            </div>
            <div class="contact-info-item">
              <div class="contact-icon-box">
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>
              </div>
              <div>
                <strong>Horário de Funcionamento</strong>
                <p>{BUSINESS['hours']}<br />{BUSINESS['hours_closed']}</p>
              </div>
            </div>
          </div>
          <div class="map-embed-wrap">
            <iframe title="Localização LeoMotors no SIA em Brasília-DF" src="{BUSINESS['map_embed']}" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe>
          </div>
          <div class="route-btn-group" style="margin-top:18px;">
            <a href="{BUSINESS['maps_url']}" target="_blank" rel="noopener noreferrer" class="btn btn-gmaps" style="flex:1;" data-track-maps="contact_card">
              {GMAPS_BADGE_SVG}
              Abrir no Google Maps
            </a>
            <a href="{BUSINESS['waze_url']}" target="_blank" rel="noopener noreferrer" class="btn btn-waze" style="flex:1;" data-track-maps="contact_card">
              {WAZE_SVG}
              Abrir no Waze
            </a>
          </div>
        </div>
        <div class="contact-card">
          <h3 style="font-family:var(--font-display);font-size:1.55rem;text-transform:uppercase;margin-bottom:6px;">Pré-Agendamento Rápido</h3>
          <p class="contact-form-lead">Preencha os dados do veículo e envie sua solicitação pronta direto para o WhatsApp da oficina.</p>
          {render_quote_form(preselected=preselected, form_location=form_location)}
        </div>
      </div>
    </div>
  </section>"""


def render_steps_section() -> str:
    return """
  <section class="section">
    <div class="container">
      <div class="section-header section-header-lined">
        <h2 class="section-title">Como Funciona o Atendimento</h2>
      </div>
      <div class="steps-grid">
        <div class="step-card">
          <span class="step-num">01</span>
          <h3>Contato Inicial</h3>
          <p>Envie o modelo do veículo e o que você notou pelo WhatsApp ou telefone para orientarmos o melhor horário.</p>
        </div>
        <div class="step-card">
          <span class="step-num">02</span>
          <h3>Avaliação Técnica</h3>
          <p>Nossa equipe no SIA faz a inspeção presencial para identificar exatamente o que precisa de manutenção.</p>
        </div>
        <div class="step-card">
          <span class="step-num">03</span>
          <h3>Aprovação Transparente</h3>
          <p>Explicamos o diagnóstico e passamos o orçamento antes de executar qualquer serviço ou troca de peça.</p>
        </div>
        <div class="step-card">
          <span class="step-num">04</span>
          <h3>Execução e Entrega</h3>
          <p>Serviço executado com peças de fabricantes conceituados e conferência final antes da entrega do veículo.</p>
        </div>
      </div>
    </div>
  </section>"""


def render_differentials_section() -> str:
    return """
  <section class="section">
    <div class="container">
      <div class="section-header section-header-lined">
        <h2 class="section-title">Por Que Escolher a Leo Motors</h2>
      </div>
      <div class="highlights-grid">
        <div class="highlight-card">
          <strong>Desde 1998 no SIA</strong>
          <p>Mais de <span data-years-since="1998">28</span> anos cuidando de veículos nacionais e importados em Brasília-DF com foco em honestidade e transparência.</p>
        </div>
        <div class="highlight-card">
          <strong>Marcas Conceituadas</strong>
          <p>Trabalhamos com fabricantes reconhecidos como Bosch, Mobil, Shell, Repsol, Cofap, Monroe, TRW, Dayco, NGK, Heliar e 3M.</p>
        </div>
        <div class="highlight-card">
          <strong>Localização Acessível</strong>
          <p>Oficina no SIA Trecho 14, Lote 05 (estacionamento da Havan), com fácil acesso e atendimento direto com a equipe técnica.</p>
        </div>
      </div>
    </div>
  </section>"""


def render_faq_section(faqs: list[tuple[str, str]]) -> str:
    items = []
    for idx, (q, a) in enumerate(faqs, 1):
        items.append(
            f"""        <details class="faq-item" data-faq-id="faq_{idx}">
          <summary>{esc(q)}</summary>
          <div class="faq-answer">{esc(a)}</div>
        </details>"""
        )
    return f"""
  <section class="section">
    <div class="container">
      <div class="section-header section-header-lined">
        <h2 class="section-title">Perguntas Frequentes</h2>
      </div>
      <div class="faq-list">
{chr(10).join(items)}
      </div>
    </div>
  </section>"""


def render_shell(
    *,
    root: str,
    canonical_path: str | None,
    title: str,
    description: str,
    og_image: str,
    page_type: str,
    service_slug: str,
    active_nav: str,
    body_html: str,
    jsonld_graph: list[dict] | None = None,
    noindex: bool = False,
    campaign_mode: bool = False,
    wa_msg: str = "",
    include_lightbox: bool = False,
) -> str:
    canonical_tag = (
        f'  <link rel="canonical" href="{SITE_BASE}/{canonical_path}" />\n'
        if canonical_path is not None
        else ""
    )
    robots_tag = '  <meta name="robots" content="noindex, nofollow" />\n' if noindex else ""
    og_url = f"{SITE_BASE}/{canonical_path}" if canonical_path is not None else f"{SITE_BASE}/"
    jsonld_block = ""
    if jsonld_graph:
        payload = json.dumps({"@context": "https://schema.org", "@graph": jsonld_graph}, ensure_ascii=False, indent=2)
        jsonld_block = f'  <script type="application/ld+json">\n{payload}\n  </script>\n'

    service_attr = f' data-service-slug="{esc(service_slug)}"' if service_slug else ""
    lightbox_html = ""
    if include_lightbox:
        lightbox_html = """
  <div class="modal-backdrop" id="lightboxModal" aria-hidden="true" role="dialog" aria-modal="true">
    <div class="lightbox-content">
      <button type="button" class="modal-close" id="lightboxClose" aria-label="Fechar imagem" style="top:-12px;right:-12px;">
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" aria-hidden="true">
          <line x1="18" y1="6" x2="6" y2="18" /><line x1="6" y1="6" x2="18" y2="18" />
        </svg>
      </button>
      <button type="button" class="lightbox-nav-btn lightbox-prev" id="lightboxPrev" aria-label="Foto anterior">
        <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
          <polyline points="15 18 9 12 15 6" />
        </svg>
      </button>
      <img id="lightboxImg" src="" alt="" />
      <button type="button" class="lightbox-nav-btn lightbox-next" id="lightboxNext" aria-label="Próxima foto">
        <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
          <polyline points="9 18 15 12 9 6" />
        </svg>
      </button>
      <div class="lightbox-meta">
        <span class="lightbox-counter" id="lightboxCounter"></span>
        <p class="lightbox-caption" id="lightboxCaption"></p>
      </div>
    </div>
  </div>"""

    head_base_script = ""
    if page_type == "error_404":
        head_base_script = (
            '  <script>\n'
            '    (function () {\n'
            '      var p = window.location.pathname || "/";\n'
            '      if (p.indexOf("/LeoMotors/") === 0 && p !== "/LeoMotors/" && p !== "/LeoMotors/404.html") {\n'
            '        document.write(\'<base href="/LeoMotors/" />\');\n'
            '      } else if (p.indexOf("/LeoMotors/") !== 0 && p.split("/").filter(Boolean).length > 1) {\n'
            '        document.write(\'<base href="/" />\');\n'
            '      }\n'
            '    })();\n'
            '  </script>\n'
        )

    return f"""<!DOCTYPE html>
<html lang="pt-BR">

<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
{head_base_script}  <title>{esc(title)}</title>
  <meta name="description" content="{esc(description)}" />
{robots_tag}{canonical_tag}  <meta name="theme-color" content="#B80E0E" />
  <meta property="og:title" content="{esc(title)}" />
  <meta property="og:description" content="{esc(description)}" />
  <meta property="og:type" content="website" />
  <meta property="og:locale" content="pt_BR" />
  <meta property="og:url" content="{esc(og_url)}" />
  <meta property="og:image" content="{SITE_BASE}/{og_image}" />
  <meta name="twitter:card" content="summary_large_image" />
  <link rel="icon" href="{root}assets/logos/favicon.ico" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500;700&family=Oswald:wght@500;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="{root}css/styles.css?v={ASSET_VER}" />
{jsonld_block}</head>

<body class="theme-dark" data-root="{root}" data-page-type="{esc(page_type)}"{service_attr}>
{render_header(root, active=active_nav, campaign_mode=campaign_mode, wa_msg=wa_msg)}
  <main>
{body_html}
  </main>
{lightbox_html}
{render_footer(root, wa_msg=wa_msg)}

  <script src="{root}js/config.js?v={ASSET_VER}"></script>
  <script src="{root}js/utm.js?v={ASSET_VER}"></script>
  <script src="{root}js/consent.js?v={ASSET_VER}"></script>
  <script src="{root}js/tracking.js?v={ASSET_VER}"></script>
  <script src="{root}js/main.js?v={ASSET_VER}"></script>
</body>

</html>
"""


def write_page(rel_path: str, content: str) -> None:
    p = OUT_DIR / rel_path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")
    print(f"GENERATED: {(OUT_DIR / rel_path).as_posix()}")


def prepare_dist() -> None:
    if OUT_DIR.exists():
        shutil.rmtree(OUT_DIR)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    # Copy static folders from src/ into dist/
    for folder in ("assets", "css", "js"):
        src_folder = SRC_DIR / folder
        if src_folder.is_dir():
            shutil.copytree(src_folder, OUT_DIR / folder)

    # Copy Apache .htaccess for production hosting (ignored by GitHub Pages)
    htaccess_src = SRC_DIR / "server" / ".htaccess"
    if htaccess_src.is_file():
        shutil.copy2(htaccess_src, OUT_DIR / ".htaccess")

    # Ensure GitHub Pages does not invoke Jekyll
    (OUT_DIR / ".nojekyll").write_text("", encoding="utf-8")

    # Copy src/index.html -> dist/index.html applying target SITE_BASE
    home_html = (SRC_DIR / "index.html").read_text(encoding="utf-8")
    home_html = home_html.replace(DEFAULT_SITE_BASE, SITE_BASE)
    write_page("index.html", home_html)

    # Sync siteBaseUrl inside dist/js/config.js with target SITE_BASE
    cfg_path = OUT_DIR / "js" / "config.js"
    if cfg_path.is_file():
        cfg_txt = cfg_path.read_text(encoding="utf-8")
        cfg_txt = re.sub(
            r"siteBaseUrl:\s*'[^']*'",
            f"siteBaseUrl: '{SITE_BASE}'",
            cfg_txt,
            count=1,
        )
        cfg_path.write_text(cfg_txt, encoding="utf-8")


def build_all() -> None:
    prepare_dist()
    sitemap_paths = [""]

    # 1. /servicos/index.html
    cards_html = []
    for s in SERVICES:
        cards_html.append(
            f"""        <a href="{s['slug']}/" class="related-card">
          <div class="related-card-media">
            {picture_tag("../", s["img"], s["img_alt"])}
          </div>
          <div class="related-card-body">
            <h3>{esc(s['short_title'])}</h3>
            <p>{esc(s['lead'])}</p>
            <span class="related-card-link">Ver detalhes do serviço &rarr;</span>
          </div>
        </a>"""
        )
    servicos_body = f"""
  <section class="page-hero">
    <div class="container">
      <nav aria-label="Breadcrumb">
        <ol class="breadcrumb">
          <li><a href="../">Início</a></li>
          <li aria-current="page">Serviços</li>
        </ol>
      </nav>
      <h1 class="page-hero-title">Serviços Automotivos <span>em Brasília</span></h1>
      <p class="page-hero-lead" style="max-width:740px;">
        Manutenção preventiva e corretiva completa para veículos nacionais e importados no SIA, Brasília-DF. Escolha o serviço abaixo para ver detalhes e solicitar atendimento pelo WhatsApp.
      </p>
      <div class="related-services-grid">
{chr(10).join(cards_html)}
      </div>
    </div>
  </section>
{render_differentials_section()}
{render_location_and_form_section(form_location="services_index")}"""

    write_page(
        "servicos/index.html",
        render_shell(
            root="../",
            canonical_path="servicos/",
            title="Serviços Automotivos em Brasília | Leo Motors",
            description="Conheça os serviços da Leo Motors no SIA em Brasília-DF: alinhamento, troca de óleo, mecânica geral, scanner, freios, suspensão, ar-condicionado e funilaria.",
            og_image="assets/photos/site/oficina-principal-hd.jpg",
            page_type="services_hub",
            service_slug="",
            active_nav="servicos",
            body_html=servicos_body,
            jsonld_graph=[
                business_jsonld(),
                breadcrumb_jsonld([("Início", f"{SITE_BASE}/"), ("Serviços", f"{SITE_BASE}/servicos/")]),
            ],
        ),
    )
    sitemap_paths.append("servicos/")

    # 2. Paginas individuais de cada servico (/servicos/<slug>/index.html)
    for s in SERVICES:
        rel_cards = []
        for rslug in s["related"]:
            rs = SERVICE_BY_SLUG[rslug]
            rel_cards.append(
                f"""        <a href="../{rs['slug']}/" class="related-card">
          <div class="related-card-media">
            {picture_tag("../../", rs["img"], rs["img_alt"])}
          </div>
          <div class="related-card-body">
            <h3>{esc(rs['short_title'])}</h3>
            <p>{esc(rs['lead'])}</p>
            <span class="related-card-link">Saiba mais &rarr;</span>
          </div>
        </a>"""
            )

        what_lis = "\n".join(f"            <li>{esc(item)}</li>" for item in s["what_we_do"])
        when_lis = "\n".join(f"            <li>{esc(item)}</li>" for item in s["when_needed"])

        service_body = f"""
  <section class="page-hero">
    <div class="container">
      <nav aria-label="Breadcrumb">
        <ol class="breadcrumb">
          <li><a href="../../">Início</a></li>
          <li><a href="../">Serviços</a></li>
          <li aria-current="page">{esc(s['short_title'])}</li>
        </ol>
      </nav>
      <div class="page-hero-grid">
        <div>
          <h1 class="page-hero-title">{esc(s['h1'])} <span>{esc(s['h1_accent'])}</span></h1>
          <p class="page-hero-lead">{esc(s['lead'])}</p>
          <div class="page-hero-actions">
            <a href="{wa_url(s['wa_msg'])}" target="_blank" rel="noopener noreferrer" class="btn btn-whatsapp btn-pill btn-lg" data-track-wa="service_hero" data-service-name="{s['slug']}" data-wa-message="{esc(s['wa_msg'])}">
              {WA_SVG}
              Solicitar atendimento pelo WhatsApp
            </a>
            <a href="tel:{BUSINESS['phone_e164']}" class="btn btn-outline-light btn-pill btn-lg" data-track-phone="service_hero" data-service-name="{s['slug']}">
              {PHONE_SVG}
              {BUSINESS['phone_display']}
            </a>
          </div>
          <p class="hero-meta-line">
            <span class="hero-meta-item">SIA, Brasília-DF (estacionamento da Havan)</span>
            <span class="hero-meta-sep" aria-hidden="true"></span>
            <span class="hero-meta-item">Desde 1998</span>
            <span class="hero-meta-sep" aria-hidden="true"></span>
            <span class="hero-meta-item">Seg a Sex, 08h às 18h</span>
          </p>
        </div>
        <div class="page-hero-media">
          {picture_tag("../../", s["img"], s["img_alt"], eager=True)}
        </div>
      </div>
    </div>
  </section>

  <section class="section">
    <div class="container">
      <div class="service-detail-grid">
        <div class="surface-panel">
          <h2>O que fazemos neste serviço</h2>
          <ul class="check-list">
{what_lis}
          </ul>
        </div>
        <div class="surface-panel">
          <h2>Quando procurar a oficina</h2>
          <ul class="check-list">
{when_lis}
          </ul>
        </div>
      </div>
    </div>
  </section>
{render_steps_section()}
{render_differentials_section()}
{render_faq_section(s["faqs"])}
{render_location_and_form_section(preselected=s["select_label"], form_location="service_page")}
  <section class="section">
    <div class="container">
      <div class="section-header section-header-lined">
        <h2 class="section-title">Outros Serviços Relacionados</h2>
      </div>
      <div class="related-services-grid">
{chr(10).join(rel_cards)}
      </div>
    </div>
  </section>"""

        service_jsonld = {
            "@type": "Service",
            "name": f"{s['short_title']} em Brasília",
            "description": s["meta_desc"],
            "serviceType": s["short_title"],
            "areaServed": {"@type": "City", "name": "Brasília"},
            "provider": {"@id": f"{SITE_BASE}/#business"},
        }
        write_page(
            f"servicos/{s['slug']}/index.html",
            render_shell(
                root="../../",
                canonical_path=f"servicos/{s['slug']}/",
                title=s["title"],
                description=s["meta_desc"],
                og_image=s["img"],
                page_type="service",
                service_slug=s["slug"],
                active_nav="servicos",
                body_html=service_body,
                jsonld_graph=[
                    business_jsonld(),
                    service_jsonld,
                    breadcrumb_jsonld(
                        [
                            ("Início", f"{SITE_BASE}/"),
                            ("Serviços", f"{SITE_BASE}/servicos/"),
                            (s["short_title"], f"{SITE_BASE}/servicos/{s['slug']}/"),
                        ]
                    ),
                ],
                wa_msg=s["wa_msg"],
            ),
        )
        sitemap_paths.append(f"servicos/{s['slug']}/")

    # 3. /historia/index.html
    historia_body = f"""
  <section class="page-hero">
    <div class="container">
      <nav aria-label="Breadcrumb">
        <ol class="breadcrumb">
          <li><a href="../">Início</a></li>
          <li aria-current="page">História</li>
        </ol>
      </nav>
      <div class="page-hero-grid">
        <div>
          <span class="editorial-kicker">SIA &bull; Brasília-DF</span>
          <h1 class="page-hero-title">Nossa História <span>Desde 1998</span></h1>
          <p class="page-hero-lead">
            Desde 1998, a Leo Motors atua no mercado automobilístico de Brasília oferecendo qualidade, segurança e tranquilidade em cada serviço prestado. Priorizamos sempre a transparência e o atendimento personalizado direto com quem entende do seu carro.
          </p>
          <p class="editorial-text">
            Inovação e atualização constante também fazem parte da nossa trajetória. Unimos equipamentos modernos, equipe experiente e peças dos fabricantes mais conceituados para cuidar de veículos nacionais e importados com a confiança de sempre.
          </p>
          <div class="page-hero-actions" style="margin-top:24px;">
            <a href="../servicos/" class="btn btn-outline-light btn-pill">Conhecer nossos serviços &rarr;</a>
            <a href="{wa_url('Olá! Acessei a página de história da Leo Motors e gostaria de agendar um atendimento.')}" target="_blank" rel="noopener noreferrer" class="btn btn-whatsapp btn-pill" data-track-wa="history_hero" data-wa-message="Olá! Acessei a página de história da Leo Motors e gostaria de agendar um atendimento.">
              {WA_SVG}
              Falar no WhatsApp
            </a>
          </div>
        </div>
        <div class="page-hero-media">
          {picture_tag("../", "assets/photos/site/historia-1998-conceito.jpg", "Conceito visual dos primórdios da Leo Motors em 1998", eager=True)}
        </div>
      </div>
    </div>
  </section>
{render_differentials_section()}
{render_location_and_form_section(form_location="history_page")}"""

    write_page(
        "historia/index.html",
        render_shell(
            root="../",
            canonical_path="historia/",
            title="Nossa História Desde 1998 | Leo Motors Brasília",
            description="Conheça a trajetória da Leo Motors em Brasília-DF desde 1998. Oficina mecânica no SIA reconhecida pela transparência e atendimento a nacionais e importados.",
            og_image="assets/photos/site/historia-1998-conceito.jpg",
            page_type="institutional",
            service_slug="",
            active_nav="historia",
            body_html=historia_body,
            jsonld_graph=[
                business_jsonld(),
                breadcrumb_jsonld([("Início", f"{SITE_BASE}/"), ("História", f"{SITE_BASE}/historia/")]),
            ],
        ),
    )
    sitemap_paths.append("historia/")

    # 4. /estrutura/index.html
    estrutura_body = f"""
  <section class="page-hero">
    <div class="container">
      <nav aria-label="Breadcrumb">
        <ol class="breadcrumb">
          <li><a href="../">Início</a></li>
          <li aria-current="page">Estrutura</li>
        </ol>
      </nav>
      <div class="page-hero-grid">
        <div>
          <h1 class="page-hero-title">Nossa Estrutura <span>no SIA</span></h1>
          <p class="page-hero-lead">
            Contamos com uma estrutura dedicada à manutenção automotiva no SIA em Brasília-DF, com pátio coberto, elevadores, boxes de atendimento e equipamentos de alinhamento e diagnóstico preparados para cuidar do seu veículo.
          </p>
          <div class="page-hero-actions">
            <a href="{BUSINESS['maps_url']}" target="_blank" rel="noopener noreferrer" class="btn btn-gmaps btn-pill" data-track-maps="structure_hero">
              {GMAPS_BADGE_SVG}
              Ver no Google Maps
            </a>
            <a href="{wa_url('Olá! Acessei a página de estrutura da Leo Motors e gostaria de visitar a oficina.')}" target="_blank" rel="noopener noreferrer" class="btn btn-whatsapp btn-pill" data-track-wa="structure_hero" data-wa-message="Olá! Acessei a página de estrutura da Leo Motors e gostaria de visitar a oficina.">
              {WA_SVG}
              Agendar visita pelo WhatsApp
            </a>
          </div>
        </div>
        <div class="page-hero-media">
          {picture_tag("../", "assets/photos/site/oficina-principal-hd.jpg", "Pátio de elevadores e equipe técnica da Leo Motors no SIA", eager=True)}
        </div>
      </div>
    </div>
  </section>

  <section class="section">
    <div class="container">
      <div class="section-header section-header-lined">
        <h2 class="section-title">Galeria Real da Oficina</h2>
      </div>
      <div class="gallery-grid">
        <figure class="gallery-card" data-full="../assets/photos/site/fachada-leomotors-hd.jpg" data-caption="Visão geral da oficina Leo Motors no SIA, Brasília-DF">
          {picture_tag("../", "assets/photos/site/fachada-leomotors-hd.jpg", "Visão geral da oficina Leo Motors no SIA")}
          <figcaption class="gallery-card-caption"><span>Visão geral da oficina</span></figcaption>
        </figure>
        <figure class="gallery-card" data-full="../assets/photos/site/alinhamento-01.jpg" data-caption="Equipamentos de alinhamento e balanceamento da Leo Motors no SIA">
          {picture_tag("../", "assets/photos/site/alinhamento-01.jpg", "Equipamentos de alinhamento e balanceamento Leo Motors")}
          <figcaption class="gallery-card-caption"><span>Alinhamento e balanceamento</span></figcaption>
        </figure>
        <figure class="gallery-card" data-full="../assets/photos/services/06-funilaria-pintura.jpg" data-caption="Área de manutenção, acabamento e polimento técnico na Leo Motors">
          {picture_tag("../", "assets/photos/services/06-funilaria-pintura.jpg", "Área de manutenção e acabamento automotivo Leo Motors")}
          <figcaption class="gallery-card-caption"><span>Área de manutenção e acabamento</span></figcaption>
        </figure>
        <figure class="gallery-card" data-full="../assets/photos/site/oficina-principal-hd.jpg" data-caption="Elevadores e boxes de atendimento no SIA, Brasília-DF">
          {picture_tag("../", "assets/photos/site/oficina-principal-hd.jpg", "Elevadores e boxes de atendimento Leo Motors")}
          <figcaption class="gallery-card-caption"><span>Elevadores e boxes</span></figcaption>
        </figure>
        <figure class="gallery-card" data-full="../assets/photos/site/fachada-leomotors-noite-hd.jpg" data-caption="Fachada iluminada do Centro Automotivo Leo Motors no SIA">
          {picture_tag("../", "assets/photos/site/fachada-leomotors-noite-hd.jpg", "Fachada iluminada da Leo Motors no SIA")}
          <figcaption class="gallery-card-caption"><span>Fachada no SIA</span></figcaption>
        </figure>
      </div>
    </div>
  </section>
{render_location_and_form_section(form_location="structure_page")}"""

    write_page(
        "estrutura/index.html",
        render_shell(
            root="../",
            canonical_path="estrutura/",
            title="Nossa Estrutura no SIA | Leo Motors Brasília",
            description="Conheça a estrutura física da Leo Motors no SIA em Brasília-DF: pátio coberto, elevadores, alinhamento, balanceamento e equipe especializada.",
            og_image="assets/photos/site/oficina-principal-hd.jpg",
            page_type="institutional",
            service_slug="",
            active_nav="estrutura",
            body_html=estrutura_body,
            jsonld_graph=[
                business_jsonld(),
                breadcrumb_jsonld([("Início", f"{SITE_BASE}/"), ("Estrutura", f"{SITE_BASE}/estrutura/")]),
            ],
            include_lightbox=True,
        ),
    )
    sitemap_paths.append("estrutura/")

    # 5. /contato/index.html
    contato_body = f"""
  <section class="page-hero">
    <div class="container">
      <nav aria-label="Breadcrumb">
        <ol class="breadcrumb">
          <li><a href="../">Início</a></li>
          <li aria-current="page">Contato</li>
        </ol>
      </nav>
      <h1 class="page-hero-title">Localização e <span>Contato no SIA</span></h1>
      <p class="page-hero-lead" style="max-width:720px;">
        Fale diretamente com a equipe da Leo Motors pelo WhatsApp ou telefone, ou trace sua rota até nossa oficina no estacionamento da Havan no SIA, Brasília-DF.
      </p>
    </div>
  </section>
{render_location_and_form_section(form_location="contact_page")}"""

    write_page(
        "contato/index.html",
        render_shell(
            root="../",
            canonical_path="contato/",
            title="Contato e Localização no SIA | Leo Motors Brasília",
            description="Endereço, telefone, WhatsApp (61) 98412-2993, horários e mapa da Leo Motors no SIA Trecho 14, Lote 05 (estacionamento da Havan), Brasília-DF.",
            og_image="assets/photos/site/fachada-leomotors-hd.jpg",
            page_type="contact",
            service_slug="",
            active_nav="contato",
            body_html=contato_body,
            jsonld_graph=[
                business_jsonld(),
                breadcrumb_jsonld([("Início", f"{SITE_BASE}/"), ("Contato", f"{SITE_BASE}/contato/")]),
            ],
        ),
    )
    sitemap_paths.append("contato/")

    # 6. Landing pages de campanhas (/campanhas/<slug>/index.html)
    for camp in CAMPAIGNS:
        symp_lis = "\n".join(f"            <li>{esc(item)}</li>" for item in camp["symptoms"])
        camp_body = f"""
  <section class="page-hero">
    <div class="container">
      <div class="page-hero-grid">
        <div>
          <span class="editorial-kicker">{esc(camp['eyebrow'])}</span>
          <h1 class="page-hero-title">{esc(camp['h1'])} <span>{esc(camp['h1_accent'])}</span></h1>
          <p class="page-hero-lead">{esc(camp['lead'])}</p>
          <div class="page-hero-actions">
            <a href="{wa_url(camp['wa_msg'])}" target="_blank" rel="noopener noreferrer" class="btn btn-whatsapp btn-pill btn-lg" data-track-wa="campaign_hero" data-service-name="{camp['service_slug']}" data-wa-message="{esc(camp['wa_msg'])}">
              {WA_SVG}
              Solicitar atendimento pelo WhatsApp
            </a>
            <a href="tel:{BUSINESS['phone_e164']}" class="btn btn-outline-light btn-pill btn-lg" data-track-phone="campaign_hero" data-service-name="{camp['service_slug']}">
              {PHONE_SVG}
              {BUSINESS['phone_display']}
            </a>
          </div>
          <p class="hero-meta-line">
            <span class="hero-meta-item">SIA Trecho 14, Lote 05 (estacionamento da Havan)</span>
            <span class="hero-meta-sep" aria-hidden="true"></span>
            <span class="hero-meta-item">Seg a Sex, 08h às 18h</span>
          </p>
        </div>
        <div class="page-hero-media">
          {picture_tag("../../", camp["img"], camp["img_alt"], eager=True)}
        </div>
      </div>
    </div>
  </section>

  <section class="section">
    <div class="container">
      <div class="surface-panel" style="max-width:860px;margin:0 auto;">
        <h2>{esc(camp['symptoms_title'])}</h2>
        <ul class="check-list">
{symp_lis}
        </ul>
      </div>
    </div>
  </section>
{render_steps_section()}
{render_differentials_section()}
{render_faq_section(camp["faqs"])}
{render_location_and_form_section(preselected=camp["select_label"], form_location="campaign_lp")}"""

        write_page(
            f"campanhas/{camp['slug']}/index.html",
            render_shell(
                root="../../",
                canonical_path=f"campanhas/{camp['slug']}/",
                title=camp["title"],
                description=camp["meta_desc"],
                og_image=camp["img"],
                page_type="campaign_lp",
                service_slug=camp["service_slug"],
                active_nav="",
                body_html=camp_body,
                jsonld_graph=[business_jsonld()],
                campaign_mode=True,
                wa_msg=camp["wa_msg"],
            ),
        )
        sitemap_paths.append(f"campanhas/{camp['slug']}/")

    # 7. /privacidade/index.html
    privacidade_body = f"""
  <section class="page-hero">
    <div class="container">
      <div class="legal-wrap">
        <nav aria-label="Breadcrumb">
          <ol class="breadcrumb">
            <li><a href="../">Início</a></li>
            <li aria-current="page">Política de Privacidade</li>
          </ol>
        </nav>
        <h1 class="page-hero-title">Política de <span>Privacidade</span></h1>
        <p class="page-hero-lead">
          Transparência sobre como este site institucional trata informações durante a sua navegação, em conformidade com a Lei Geral de Proteção de Dados (LGPD, Lei nº 13.709/2018).
        </p>
        <div class="legal-content">
          <h2>1. Identificação do Controlador</h2>
          <p><strong>{BUSINESS['legal']}</strong> (nome fantasia Leo Motors - Centro Automotivo), CNPJ {BUSINESS['cnpj']}, localizada no {BUSINESS['address']}.</p>

          <h2>2. Quais dados este site coleta</h2>
          <p>Este é um site institucional estático. Nós não mantemos banco de dados próprio neste endereço para armazenar formulários ou cadastros de visitantes.</p>
          <ul>
            <li><strong>Formulário de pré-agendamento:</strong> os campos preenchidos (nome, telefone, serviço desejado, modelo do veículo e detalhes) são usados exclusivamente no seu navegador para montar uma mensagem direcionada ao WhatsApp comercial da oficina. O envio só ocorre se você confirmar a mensagem dentro do próprio WhatsApp.</li>
            <li><strong>Preferência de privacidade:</strong> armazenamos localmente no seu navegador (localStorage) apenas a sua escolha de consentimento de cookies.</li>
            <li><strong>Análise e medição de campanhas (opcionais):</strong> somente quando você autoriza expressamente no banner de consentimento, ferramentas como Google Analytics 4, Google Tag Manager e Meta Pixel podem registrar dados técnicos de navegação (páginas visitadas, cliques em botões e parâmetros UTM de campanha), sem envio de nome, telefone ou texto digitado por você.</li>
          </ul>

          <h2>3. Finalidade e base legal</h2>
          <p>Os recursos essenciais operam para permitir o funcionamento técnico e a segurança do site. Os recursos opcionais de análise e medição de anúncios operam exclusivamente mediante seu consentimento, que pode ser recusado ou revogado a qualquer momento.</p>

          <h2>4. Compartilhamento com terceiros e recursos incorporados</h2>
          <p>Ao clicar nos botões de WhatsApp, Google Maps, Waze ou Instagram, você é redirecionado para serviços externos sujeitos às políticas de privacidade de cada plataforma. Além disso, o site utiliza fontes tipográficas do Google Fonts e mapa interativo incorporado do Google Maps (carregado sob demanda) para facilitar a visualização da rota até a oficina no SIA. Ferramentas opcionais de mensuração (Google Analytics 4, Google Tag Manager e Meta Pixel) só são ativadas quando configuradas e autorizadas por você.</p>

          <h2>5. Seus direitos sob a LGPD</h2>
          <p>Você pode solicitar esclarecimentos sobre o tratamento de dados, revogar seu consentimento de cookies a qualquer momento pelo botão abaixo ou entrar em contato diretamente com nossa equipe pelo telefone/WhatsApp <a href="tel:{BUSINESS['phone_e164']}">{BUSINESS['phone_display']}</a>.</p>

          <div style="margin-top:24px;">
            <button type="button" class="btn btn-outline-light btn-pill" data-open-consent>Gerenciar preferências de cookies</button>
          </div>
        </div>
      </div>
    </div>
  </section>"""

    write_page(
        "privacidade/index.html",
        render_shell(
            root="../",
            canonical_path="privacidade/",
            title="Política de Privacidade | Leo Motors Brasília",
            description="Política de Privacidade da Leo Motors (Brasília-DF) em conformidade com a LGPD. Saiba como o site trata dados e como gerenciar seu consentimento.",
            og_image="assets/photos/site/fachada-leomotors-noite-hd.jpg",
            page_type="legal",
            service_slug="",
            active_nav="",
            body_html=privacidade_body,
            jsonld_graph=[
                breadcrumb_jsonld([("Início", f"{SITE_BASE}/"), ("Política de Privacidade", f"{SITE_BASE}/privacidade/")])
            ],
        ),
    )
    sitemap_paths.append("privacidade/")

    # 8. /cookies/index.html
    cookies_body = f"""
  <section class="page-hero">
    <div class="container">
      <div class="legal-wrap">
        <nav aria-label="Breadcrumb">
          <ol class="breadcrumb">
            <li><a href="../">Início</a></li>
            <li aria-current="page">Política de Cookies</li>
          </ol>
        </nav>
        <h1 class="page-hero-title">Política de <span>Cookies</span></h1>
        <p class="page-hero-lead">
          Explicação clara sobre as tecnologias de armazenamento e medição utilizadas no site da Leo Motors e como você controla suas preferências.
        </p>
        <div class="legal-content">
          <h2>1. Categorias de tecnologias utilizadas</h2>
          <ul>
            <li><strong>Estritamente necessários (sempre ativos):</strong> utilizados apenas para garantir o funcionamento adequado das páginas, carregamento de fontes (Google Fonts), mapa interativo de localização (Google Maps Embed) e registro da sua decisão no gerenciador de consentimento (chave local <code>leomotors_consent_v1</code>).</li>
            <li><strong>Análise e desempenho (opcional, desmarcado por padrão):</strong> quando autorizado por você e com integração ativa, permite medir visualizações de páginas, interesse nos serviços e desempenho de navegação via Google Tag Manager / Google Analytics 4, respeitando o Google Consent Mode v2.</li>
            <li><strong>Publicidade e medição de campanhas (opcional, desmarcado por padrão):</strong> quando autorizado por você e com integração ativa, permite mensurar resultados de anúncios no Google Ads e Meta Ads (Facebook e Instagram) e preservar parâmetros UTM de origem durante a sessão.</li>
          </ul>

          <h2>2. Como alterar ou revogar sua escolha</h2>
          <p>Você pode aceitar, recusar ou personalizar suas preferências a qualquer momento clicando no botão abaixo ou no link "Preferências de Cookies" no rodapé de qualquer página. Também é possível limpar ou bloquear cookies diretamente nas configurações do seu navegador.</p>

          <div style="margin-top:24px;display:flex;flex-wrap:wrap;gap:12px;">
            <button type="button" class="btn btn-whatsapp btn-pill" data-open-consent>Alterar preferências de cookies</button>
            <a href="../privacidade/" class="btn btn-outline-light btn-pill">Ler Política de Privacidade</a>
          </div>
        </div>
      </div>
    </div>
  </section>"""

    write_page(
        "cookies/index.html",
        render_shell(
            root="../",
            canonical_path="cookies/",
            title="Política de Cookies | Leo Motors Brasília",
            description="Saiba quais cookies e tecnologias opcionais o site da Leo Motors utiliza e gerencie suas preferências de privacidade e consentimento LGPD.",
            og_image="assets/photos/site/fachada-leomotors-noite-hd.jpg",
            page_type="legal",
            service_slug="",
            active_nav="",
            body_html=cookies_body,
            jsonld_graph=[
                breadcrumb_jsonld([("Início", f"{SITE_BASE}/"), ("Política de Cookies", f"{SITE_BASE}/cookies/")])
            ],
        ),
    )
    sitemap_paths.append("cookies/")

    # 9. /404.html
    body_404 = f"""
  <section class="error-404-wrap">
    <div class="container" style="max-width:640px;">
      <div class="error-404-code">404</div>
      <h1 class="page-hero-title" style="font-size:clamp(1.7rem,4vw,2.4rem);">Página não encontrada</h1>
      <p class="page-hero-lead">
        O endereço que você tentou acessar não existe ou foi movido. Use os atalhos abaixo para voltar ao site da Leo Motors ou falar com nossa equipe no SIA.
      </p>
      <div class="page-hero-actions" style="justify-content:center;">
        <a href="./" class="btn btn-outline-light btn-pill">Voltar ao Início</a>
        <a href="servicos/" class="btn btn-outline-light btn-pill">Ver Serviços</a>
        <a href="{wa_url('Olá! Acessei o site da Leo Motors e preciso de ajuda para encontrar um serviço.')}" target="_blank" rel="noopener noreferrer" class="btn btn-whatsapp btn-pill" data-track-wa="error_404" data-wa-message="Olá! Acessei o site da Leo Motors e preciso de ajuda para encontrar um serviço.">
          {WA_SVG}
          Falar no WhatsApp
        </a>
      </div>
    </div>
  </section>"""

    write_page(
        "404.html",
        render_shell(
            root="./",
            canonical_path=None,
            title="Página não encontrada | Leo Motors Brasília",
            description="Página não encontrada no site da Leo Motors - Centro Automotivo em Brasília-DF.",
            og_image="assets/photos/site/fachada-leomotors-noite-hd.jpg",
            page_type="error_404",
            service_slug="",
            active_nav="",
            body_html=body_404,
            noindex=True,
        ),
    )

    # 10. sitemap.xml
    url_entries = []
    for rel in sitemap_paths:
        loc = f"{SITE_BASE}/{rel}" if rel else f"{SITE_BASE}/"
        prio = "1.0" if rel == "" else ("0.9" if rel.startswith("servicos/") else "0.7")
        if rel in ("privacidade/", "cookies/"):
            prio = "0.3"
        url_entries.append(
            f"  <url>\n    <loc>{loc}</loc>\n    <changefreq>monthly</changefreq>\n    <priority>{prio}</priority>\n  </url>"
        )
    sitemap_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(url_entries)
        + "\n</urlset>\n"
    )
    (OUT_DIR / "sitemap.xml").write_text(sitemap_xml, encoding="utf-8")
    print(f"GENERATED: {(OUT_DIR / 'sitemap.xml').as_posix()} ({len(sitemap_paths)} URLs)")

    robots_txt = (
        "User-agent: *\n"
        "Allow: /\n"
        "Disallow: /manual-da-marca.html\n"
        "Disallow: /docs/\n\n"
        f"Sitemap: {SITE_BASE}/sitemap.xml\n"
    )
    (OUT_DIR / "robots.txt").write_text(robots_txt, encoding="utf-8")
    print(f"GENERATED: {(OUT_DIR / 'robots.txt').as_posix()}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build static dist/ for Leo Motors.")
    parser.add_argument(
        "--base-url",
        default=os.environ.get("SITE_BASE_URL", DEFAULT_SITE_BASE),
        help="Canonical base URL without trailing slash (ex.: https://leomotors.com.br)",
    )
    parser.add_argument(
        "--out-dir",
        default="dist",
        help="Output directory for generated static bundle (default: dist)",
    )
    parser.add_argument(
        "--watch",
        action="store_true",
        help="Observa alteracoes em src/ e scripts/build_pages.py e regera dist/ automaticamente",
    )
    return parser.parse_args()


def _snapshot_watched_files() -> dict[str, tuple[int, int]]:
    snap: dict[str, tuple[int, int]] = {}
    targets = list(SRC_DIR.rglob("*")) if SRC_DIR.is_dir() else []
    targets.append(pathlib.Path(__file__))
    for p in targets:
        if p.is_file():
            try:
                st = p.stat()
                snap[p.as_posix()] = (st.st_mtime_ns, st.st_size)
            except OSError:
                pass
    return snap


def watch_loop() -> None:
    build_all()
    prev = _snapshot_watched_files()
    print("\n[watch] Observando src/ e scripts/build_pages.py... (Ctrl+C para encerrar)")
    try:
        while True:
            time.sleep(0.6)
            curr = _snapshot_watched_files()
            if curr != prev:
                changed = [k for k in set(curr) | set(prev) if curr.get(k) != prev.get(k)]
                prev = curr
                ts = time.strftime("%H:%M:%S")
                print(f"\n[watch {ts}] Alteracao detectada ({len(changed)} arquivo(s)). Reconstruindo dist/...")
                try:
                    build_all()
                    print(f"[watch {ts}] dist/ atualizado com sucesso.")
                except Exception as exc:
                    print(f"[watch {ts}] Erro no build: {exc}")
    except KeyboardInterrupt:
        print("\n[watch] Encerrado.")


if __name__ == "__main__":
    args = parse_args()
    SITE_BASE = args.base_url.rstrip("/")
    OUT_DIR = pathlib.Path(args.out_dir)
    if args.watch:
        watch_loop()
    else:
        build_all()
