from sqlalchemy import create_engine, text
from openpyxl import load_workbook
from openpyxl.styles import PatternFill
from openpyxl.worksheet.datavalidation import DataValidation
import unicodedata


def conv(input_str):
    if input_str and isinstance(input_str, str):
        normalized_str = unicodedata.normalize('NFD', input_str)
        # Build translation table to remove diacritical marks
        translation_table = str.maketrans('áéíóöőúüűÁÉÍÓÖŐÚÜŰ',
                                          'aeiooouuuAEIOOOUUU')
        # Translate the normalized string using the translation table
        translated_str = normalized_str.translate(translation_table)
        # Remove the remaining diacritical marks
        cleaned_str = ''.join(c for c in translated_str if not unicodedata.combining(c)).lower()
        return cleaned_str
    return input_str


def adjust_column_widths(worksheet):
    for column in worksheet.columns:
        max_length = 0
        column = list(column)
        column_letter = column[0].column_letter  # Get the column letter
        for cell in column:
            try:
                cell_length = len(str(cell.value))
                if cell_length > max_length:
                    max_length = cell_length
            except:
                pass
        adjusted_width = (max_length + 2)
        worksheet.column_dimensions[column_letter].width = adjusted_width


hint = {}
wb_hint = load_workbook("cat_hint.xlsx")
ws_hint = wb_hint.active
for adat in ws_hint.iter_rows(max_col=4, min_row=2, values_only=True):
    hint[conv(adat[0])] = (conv(adat[1]), conv(adat[2]), conv(adat[3]))

db_url = 'postgresql://postgres:postgres@localhost/flask_exptrack'
db = create_engine(db_url).connect()

shop_db = db.execute(text('SELECT * FROM shop')).fetchall()
shops = {conv(shop[1]):(shop[0], shop[2]) for shop in shop_db}
category_db = db.execute(text('SELECT * FROM category')).fetchall()
categories = {conv(cat[1]):cat[0] for cat in category_db}
payment = db.execute(text('SELECT * FROM payment')).fetchall()
payments = {conv(pay[1]):pay[0] for pay in payment}

sheets = {'2023jan':'2023-01-01', '2023feb':'2023-02-01', '2023mar':'2023-03-01', '2023apr':'2023-04-01',
          '2023maj':'2023-05-01', '2023jun':'2023-06-01', '2023jul':'2023-07-01', '2023aug':'2023-08-01',
          '2023szept':'2023-09-01', '2023okt':'2023-10-01', '2023nov':'2023-11-01', '2023dec':'2023-12-01'}

wb = load_workbook("C:/Users/adurugy/Documents/Koltsegek_2023-tol.xlsx")
wb_out = load_workbook('postgres2023.xlsx')
for sheet in sheets:
    ws = wb[sheet]
    if sheet in wb_out.sheetnames:
        ws_out = wb_out[sheet]
        ws_out.delete_rows(1, ws_out.max_row)
    wb_out.create_sheet(sheet)
    ws_out = wb_out[sheet]
    fizetes = 'atutalas'
    dv = DataValidation(type="list", formula1=f"=categories", allow_blank=True)
    sorok = []

    for row in ws.iter_rows(max_col=4, values_only=True):
        if conv(row[2]) in payments:    #beállitja a fizetési modot
            fizetes = payments[row[2]]
        if row[0] or row[1] or row[2]:
            if row[0] and row[1]:
                if conv(row[0]) in shops:
                    sorok.append([sheets[sheet], shops[conv(row[0])][0], row[1], fizetes, shops[conv(row[0])][1], ''])
                elif conv(row[0]) in hint:
                    sorok.append([sheets[sheet], shops[hint[conv(row[0])][0]][0], row[1], fizetes, categories[hint[conv(row[0])][1]], hint[conv(row[0])][2]])
                else:
                    if row[3] and row[3] not in ['atutalas', 'kp']:
                        sorok.append([sheets[sheet], 1, row[1], fizetes, '', row[0]+" "+str(row[2])])
                    else:
                        sorok.append([sheets[sheet], 1, row[1], fizetes, '', row[0]])

    ws_out.append(['date', 'shop_id', 'price', 'payment_id', 'category_id', 'note', 'category_sel'])
    red_fill = PatternFill(start_color="FFF08080", end_color="FFF08080", fill_type="solid")
    for sor in sorok:
        ws_out.append(sor)
        row = ws_out.max_row  # Get the last row number
        cell = ws_out.cell(row=row, column=5)
        cell_list = ws_out.cell(row=row, column=7)
        if cell.value == '':
            cell.value = f'=match(G{row},categories,0)'
            cell.fill = red_fill
            dv.add(cell_list)
            cell_list.fill = red_fill

        ws_out.add_data_validation(dv)
        adjust_column_widths(ws_out)
wb_out.save(filename='postgres2023.xlsx')
wb_out.close()
wb.close()


