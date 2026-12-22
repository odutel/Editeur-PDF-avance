@echo off
rem Lance l'editeur sous Windows (mode UTF-8, sans fenetre noire). Glisser un PDF sur ce fichier pour l'ouvrir.
start "" pyw -3 -X utf8 "%~dp0scripts\pdf_page_picker.py" %*
