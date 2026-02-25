from fpdf import FPDF

class ReceiptPDF(FPDF):
    def header(self):
        self.set_font('Arial', 'B', 15)
        self.cell(0, 10, 'Private Psychotherapy Clinic', 0, 1, 'C')
        self.ln(10)

    def footer(self):
        self.set_y(-15)
        self.set_font('Arial', 'I', 8)
        self.cell(0, 10, 'Page ' + str(self.page_no()) + '/{nb}', 0, 0, 'C')

def get_receipt_pdf_bytes(payment):
    pdf = ReceiptPDF()
    pdf.alias_nb_pages()
    pdf.add_page()
    pdf.set_font('Arial', '', 12)

    pdf.cell(0, 10, f'Receipt Number: {payment.receipt_number}', 0, 1)
    pdf.cell(0, 10, f'Date: {payment.date.strftime("%Y-%m-%d")}', 0, 1)
    pdf.cell(0, 10, f'Patient Name: {payment.patient.name}', 0, 1)

    pdf.ln(10)
    pdf.set_font('Arial', 'B', 12)
    pdf.cell(0, 10, f'Amount Received: ${payment.amount:.2f}', 0, 1)

    pdf.ln(20)
    pdf.set_font('Arial', '', 12)
    pdf.cell(0, 10, 'Thank you for your payment.', 0, 1, 'C')

    return pdf.output(dest='S').encode('latin-1')
