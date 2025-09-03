#!/usr/bin/env python3
"""
Beautiful LIMS Configurator Web App
==================================

Separate HTML template with modern, clean design using card-style dynamic subtests.
"""
from flask import Flask, render_template, request
from selenium_function import run_lims_automation
# -----------------------------------------------------------------------------
# Flask setup
# -----------------------------------------------------------------------------
app = Flask(__name__)

@app.route('/', methods=['GET','POST'])
def index():
    log = ""
    if request.method == 'POST':
        header = request.form['header']
        subtest_names = request.form.getlist('subtest_name')
        subtest_types = request.form.getlist('subtest_type')
        subtests = list(zip(subtest_names, subtest_types))

        discipline = request.form['discipline']
        groupe_parent = request.form['groupe_parent']
        type_echantillon = request.form['type_echantillon']
        type_contenant = request.form['type_contenant']

        # --- log
        # Call Selenium automation
        log = run_lims_automation(header, subtests, discipline, groupe_parent, type_echantillon, type_contenant)

    return render_template('base.html', log=log)

if __name__ == '__main__':
    app.run(debug=True)