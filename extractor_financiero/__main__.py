"""
Este archivo es el primero que se ejecuta cuando ejecutamos el programa. Escrimibimos en la terminal 
python -m extractor_financiero y el programa busca diractamente el archivo llamado __main__.py. 
Este archivo lo que hace es llamar a la funcion main_interactive del archivo cli.py donde se encuentra
la estructura principal del proyecto Y a partir de esta se va llamando a las distintas funciones que 
hay en los distintos archivos para que el programa realice las acciones que queremos.
"""

try:
    from .cli import main_interactive
except Exception:
    from extractor_financiero.cli import main_interactive
"""
Esta línea sirve para que el programa solo empiece cuando tú lo ejecutas directamente,
y no se dispare solo si alguien lo importa como módulo.
"""
if __name__ == "__main__":
    main_interactive()

