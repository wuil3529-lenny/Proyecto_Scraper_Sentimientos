if __name__ == "__main__":
    import importlib
    link = input("Introduce el link de Mercado Libre: ")
    print("[*] Iniciando proceso...")

    executor = None
    candidates = ['scraper', 'runner', 'ejecutor', 'scraper_main', 'main', 'main_scraper']
    for mod in candidates:
        try:
            m = importlib.import_module(mod)
            func = getattr(m, 'ejecutar_proyecto_1', None)
            if callable(func):
                executor = func
                break
        except Exception:
            continue

    if executor is None:
        print("[-] No se encontró la función ejecutar_proyecto_1 en el proyecto.")
    else:
        if executor(link):
            print("[+] Proceso completado. Revisa la carpeta Data.")
        else:
            print("[-] Falló el proceso.")