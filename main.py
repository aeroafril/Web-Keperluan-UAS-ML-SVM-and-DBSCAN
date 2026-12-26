import os

import joblib
import numpy as np
import pandas as pd
from flask import Flask, render_template, request, jsonify
from sklearn.metrics import pairwise_distances_argmin_min

app = Flask(__name__, template_folder='templates', static_folder='static')

basedir = os.path.abspath(os.path.dirname(__file__))
pathClustering = os.path.join(basedir, 'model', 'modelClustering-DBSCAN.pkl')
pathKlasifikasi = os.path.join(basedir, 'model', 'modelKlasifikasi-SVM.pkl')

# Kalau file model tidak ada / rusak, aplikasi langsung berhenti dengan pesan error yang jelas
bundleClustering = joblib.load(pathClustering)    # dict: model, scaler, fitur, eps
modelKlasifikasi = joblib.load(pathKlasifikasi)   # Pipeline: OneHotEncoder + SVM

# Nilai yang valid, sesuai dataset car evaluation
pilihanKlasifikasi = {
    'buying': ['vhigh', 'high', 'med', 'low'],
    'maint': ['vhigh', 'high', 'med', 'low'],
    'doors': ['2', '3', '4', '5more'],
    'persons': ['2', '4', 'more'],
    'lug_boot': ['small', 'med', 'big'],
    'safety': ['low', 'med', 'high'],
}

labelKlasifikasi = {
    'unacc': 'Tidak layak (unacc)',
    'acc': 'Layak (acc)',
    'good': 'Bagus (good)',
    'vgood': 'Sangat bagus (vgood)',
}

labelClustering = {
    -1: 'Noise: pola belanja tidak umum',
    0: 'Cluster 0: pelanggan umum (mayoritas)',
    1: 'Cluster 1: Fresh & Frozen sangat rendah, Grocery & Detergents tinggi',
}


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/predict/klasifikasi', methods=['POST'])
def predictKlasifikasi():
    try:
        data = request.get_json(silent=True) or {}

        baris = {}
        for kolom, pilihan in pilihanKlasifikasi.items():
            nilai = str(data.get(kolom, '')).strip()
            if nilai not in pilihan:
                return jsonify({'status': 'error',
                                'message': f'{kolom} harus salah satu dari {pilihan}'}), 400
            baris[kolom] = nilai

        kelas = modelKlasifikasi.predict(pd.DataFrame([baris]))[0]

        return jsonify({
            'status': 'success',
            'prediction': labelKlasifikasi[kelas],
            'kelas': str(kelas),
        })
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


@app.route('/predict/clustering', methods=['POST'])
def predictClustering():
    try:
        data = request.get_json(silent=True) or {}
        fitur = bundleClustering['fitur']

        try:
            nilai = [float(data[kolom]) for kolom in fitur]
        except (KeyError, TypeError, ValueError):
            return jsonify({'status': 'error',
                            'message': f'Isi semua kolom dengan angka: {fitur}'}), 400
        if not all(np.isfinite(v) and v >= 0 for v in nilai):
            return jsonify({'status': 'error',
                            'message': 'Nilai harus angka 0 atau lebih'}), 400

        # Preprocessing harus sama dengan notebook: log1p lalu StandardScaler
        dataBaru = pd.DataFrame([nilai], columns=fitur)
        dataScale = bundleClustering['scaler'].transform(np.log1p(dataBaru))

        # DBSCAN tidak punya predict(), jadi cari core point terdekat
        model = bundleClustering['model']
        indeks, jarak = pairwise_distances_argmin_min(dataScale, model.components_)

        cluster = -1
        if jarak[0] <= model.eps:
            cluster = int(model.labels_[model.core_sample_indices_[indeks[0]]])

        return jsonify({
            'status': 'success',
            'prediction': labelClustering.get(cluster, f'Cluster {cluster}'),
            'cluster': cluster,
        })
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


if __name__ == '__main__':
    app.run(debug=True, port=5000)