class DocumentoPDF:
    def imprimir(self):
        return "Imprimindo documento PDF..."

class DocumentoWord:
    def imprimir(self):
        return "Imprimindo documento word..."

def documento_imprimir(documento):
    print(documento.imprimir())

documento_imprimir(DocumentoPDF())
documento_imprimir(DocumentoWord())
