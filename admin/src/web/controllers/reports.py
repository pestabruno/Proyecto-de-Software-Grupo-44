import decimal
from flask import flash, jsonify, Blueprint, render_template, redirect, url_for
import matplotlib.pyplot as plt
import pandas as pd
import os
from src.web.permissions import login_required, permission_required
from src.core.models.charges import get_charges_debt, get_charges_per_month
from src.core.models.work_log import get_propuestas_ranking
from src.core.models.jya import get_amount_scholarship, count_people_with_cud
from src.core.models.horses import get_horses_by_location
import matplotlib
matplotlib.use('Agg')  
reports_blueprint = Blueprint('reports', __name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

GRAPH_FOLDER = os.path.join(BASE_DIR, '..', '..', '..', 'static', 'graphs')


@reports_blueprint.route('/reportes')
@login_required
@permission_required('reports_index')
def reportes():
    """Obtiene los datos de los reportes y los pasa al template"""

    try:

        charges = report_charges()  
        ranking = report_rank_proposal()  
        horse = report_horse_location()

        files_to_remove = [
            'scholarship_pie.png',
            'scholarship_bar.png',
            'cud_bar_chart.png',
            'income_stacked_bar.png'
        ]

        for file_name in files_to_remove:
            file_path = os.path.join(GRAPH_FOLDER, file_name)
            if os.path.exists(file_path):
                os.remove(file_path)

        becas = graphic_scholarship()
        cargos = graphic_charges()
        cud = graphic_cud()
    
        return render_template(
            'reports.html',
            charges=charges, 
            ranking=ranking,  
            horse=horse,
            becas=becas,
            cargos=cargos,
            cud=cud
        )
    except ValueError as e:
        flash(str(e), "error")
        return redirect(url_for('reports.reportes'))


def report_charges():
    try:
        charges = get_charges_debt() 
        return charges  
    except ValueError as e:
        flash(str(e), "error")
        return jsonify({'error': str(e)}), 400


def report_rank_proposal():
    try:
        ranking = get_propuestas_ranking()  
        return ranking 
    except ValueError as e:
        flash(str(e), "error")
        return jsonify({'error': str(e)}), 400


def report_horse_location():
    try:
        ranking = get_horses_by_location()
        return ranking
    except ValueError as e:
        flash(str(e), "error")
        return jsonify({'error': str(e)}), 400


def graphic_scholarship():
    try:
        data = get_amount_scholarship()  
        if not data:  
            return False

        labels = ['Becados', 'No Becados']
        counts = [
            item[1] for item in sorted(
                data,
                key=lambda x: x[0],
                reverse=True)]
        colors = ['skyblue', 'lightcoral'] 

 
        plt.figure(figsize=(8, 6))
        plt.pie(
            counts,
            labels=labels,
            autopct='%1.1f%%',
            colors=colors,
            startangle=140)
        plt.title('Distribución de JyA Becados y No Becados', fontsize=16)
        plt.savefig(
            os.path.join(
                GRAPH_FOLDER,
                'scholarship_pie.png'),
            bbox_inches='tight')
        plt.close()

        plt.figure(figsize=(8, 6))
        plt.bar(labels, counts, color=colors)
        plt.title('Distribución de JyA Becados y No Becados', fontsize=16)
        plt.xlabel('Categoría')
        plt.ylabel('Cantidad')
        plt.savefig(
            os.path.join(
                GRAPH_FOLDER,
                'scholarship_bar.png'),
            bbox_inches='tight')
        plt.close()
        return True

    except ValueError as e:
        flash(str(e), "error")
        return jsonify({'error': str(e)}), 400


def graphic_charges():
    try:
        data = get_charges_per_month()
        if not data:  
            return False

        df = pd.DataFrame(data, columns=['year', 'month', 'total_income'])
        pivot_table = df.pivot(
            index='year',
            columns='month',
            values='total_income').fillna(0)

    
        pivot_table.plot(
            kind='bar',
            stacked=True,
            figsize=(10, 6),
            cmap='tab20'
        )
        plt.title('Ingresos por Año y Mes')
        plt.xlabel('Año')
        plt.ylabel('Total Ingresos')
        plt.legend(title='Mes', bbox_to_anchor=(1.05, 1), loc='upper left')
        plt.tight_layout()
        plt.savefig(
            os.path.join(
                GRAPH_FOLDER,
                'income_stacked_bar.png'),
            bbox_inches='tight')
        plt.close()
        return True

    except ValueError as e:
        flash(str(e), "error")
        return jsonify(
            {'error': 'Error al generar gráfico de ingresos', 'message': str(e)}), 400


def graphic_cud():
    try:
        with_cud, without_cud = count_people_with_cud()
        if with_cud == 0 and without_cud == 0:  
            return False

        labels = ['Con CUD', 'Sin CUD']
        counts = [with_cud, without_cud]
        colors = ['skyblue', 'lightcoral']


        plt.figure(figsize=(8, 6))
        plt.bar(labels, counts, color=colors)
        plt.title(
            'Cantidad de Personas con y Sin Certificado Único de Discapacidad',
            fontsize=16)
        plt.xlabel('Categoría')
        plt.ylabel('Cantidad')
        plt.savefig(
            os.path.join(
                GRAPH_FOLDER,
                'cud_bar_chart.png'),
            bbox_inches='tight')
        plt.close()
        return True

    except ValueError as e:
        flash(str(e), "error")
        return jsonify(
            {'error': 'Error al generar gráfico de CUD', 'message': str(e)}), 400
