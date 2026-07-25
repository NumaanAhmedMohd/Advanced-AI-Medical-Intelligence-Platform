from flask import Blueprint, request, jsonify, render_template, current_app
from .database import Prediction
from . import db
from .utils import allowed_file, save_upload
from .model import predict, get_model
from .gradcam import generate_gradcam
from .report import generate_report
import os

main = Blueprint('main', __name__)


@main.route('/')
def index():
    return render_template('index.html')


@main.route('/api/predict', methods=['POST'])
def api_predict():
    if 'image' not in request.files:
        return jsonify({'error': 'No image file in request'}), 400

    file = request.files['image']

    if not file.filename or not allowed_file(file.filename):
        return jsonify({'error': 'Invalid file type. Please upload PNG or JPG.'}), 400

    upload_folder = current_app.config['UPLOAD_FOLDER']

    try:
        filename, filepath = save_upload(file, upload_folder)
        model = get_model()
        label, confidence = predict(filepath)

        gradcam_name = f"cam_{filename}"
        gradcam_filepath = os.path.join(upload_folder, gradcam_name)
        generate_gradcam(filepath, model, gradcam_filepath)

        report_text = generate_report(label, confidence)

        record = Prediction()
        record.filename = filename
        record.original_filename = file.filename
        record.predicted_class = label
        record.confidence = confidence
        record.gradcam_path = gradcam_name
        record.report = report_text
        db.session.add(record)
        db.session.commit()

        return jsonify({
            'id': record.id,
            'prediction': label,
            'confidence': round(confidence * 100, 2),
            'image_url': f'/static/uploads/{filename}',
            'gradcam_url': f'/static/uploads/{gradcam_name}',
            'report': report_text,
            'timestamp': record.timestamp.strftime('%Y-%m-%d %H:%M:%S')
        })

    except FileNotFoundError as e:
        return jsonify({'error': str(e)}), 503
    except Exception as e:
        current_app.logger.error(f"Prediction error: {e}")
        return jsonify({'error': 'An error occurred during analysis. Please try again.'}), 500


@main.route('/api/history', methods=['GET'])
def api_history():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)

    paginated = Prediction.query.order_by(
        Prediction.timestamp.desc()
    ).paginate(page=page, per_page=per_page, error_out=False)

    return jsonify({
        'total': paginated.total,
        'pages': paginated.pages,
        'current_page': paginated.page,
        'predictions': [r.to_dict() for r in paginated.items]
    })


@main.route('/api/prediction/<int:pred_id>', methods=['GET'])
def api_prediction_detail(pred_id):
    record = Prediction.query.get_or_404(pred_id)
    return jsonify(record.to_dict())


@main.route('/api/stats', methods=['GET'])
def api_stats():
    total = Prediction.query.count()
    pneumonia_count = Prediction.query.filter_by(predicted_class='Pneumonia').count()
    normal_count = Prediction.query.filter_by(predicted_class='Normal').count()

    return jsonify({
        'total_predictions': total,
        'pneumonia_cases': pneumonia_count,
        'normal_cases': normal_count
    })


@main.route('/api/prediction/<int:pred_id>', methods=['DELETE'])
def api_delete_prediction(pred_id):
    record = Prediction.query.get_or_404(pred_id)
    db.session.delete(record)
    db.session.commit()
    return jsonify({'message': 'Deleted successfully'})
