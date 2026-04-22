from flask import Flask, render_template, request, redirect, url_for
from config import Config
from models import db, User, ClientRequest, Design, CostEstimation
from ai_generator import generate_multiple_images
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config.from_object(Config)

# =========================
# FOLDERS SETUP ✅
# =========================
UPLOAD_FOLDER = 'static/uploads'
AI_FOLDER = 'static/ai_generated'
SAMPLE_FOLDER = 'static/sample'

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(AI_FOLDER, exist_ok=True)
os.makedirs(SAMPLE_FOLDER, exist_ok=True)

db.init_app(app)

# =========================
# AI MODEL ✅
# =========================
class AIDesign(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    prompt = db.Column(db.String(300))
    image_path = db.Column(db.String(300))
    original_image = db.Column(db.String(300))  # ✅ IMPORTANT

with app.app_context():
    db.create_all()

# =========================
# IMAGE COMPARISON
# =========================
def compare_images(uploaded, ai_image):
    return 75  # demo

# =========================
# ROUTES
# =========================

@app.route('/')
def home():
    return render_template('home.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        role = request.form['role']

        user = User.query.filter_by(username=username).first()

        if not user:
            user = User(username=username, role=role)
            db.session.add(user)
            db.session.commit()

        if role == "client":
            return redirect('/client')
        elif role == "designer":
            return redirect('/designer')
        elif role == "manager":
            return redirect('/manager')
        else:
            return redirect('/admin')

    return render_template('login.html')


# =========================
# CLIENT (UPLOAD + AI GENERATION)
# =========================
@app.route('/client', methods=['GET', 'POST'])
def client():
    if request.method == 'POST':

        try:
            # =========================
            # ✅ SAVE CLIENT DATA
            # =========================
            data = ClientRequest(
                jewelry_type=request.form.get('type'),
                material=request.form.get('material'),
                stone=request.form.get('stone'),
                budget=float(request.form.get('budget', 0)),
                description=request.form.get('description')
            )

            db.session.add(data)
            db.session.commit()

            print("✅ Client Request Saved")

            # =========================
            # ✅ HANDLE IMAGE UPLOAD
            # =========================
            file = request.files.get('image')

            if file and file.filename != "":
                filename = secure_filename(file.filename)

                upload_folder = os.path.join("static", "uploads")
                os.makedirs(upload_folder, exist_ok=True)

                full_path = os.path.join(upload_folder, filename)
                relative_path = os.path.join("uploads", filename).replace("\\", "/")

                file.save(full_path)

                print("✅ Uploaded Image:", relative_path)

                # =========================
                # 🤖 GENERATE MULTIPLE AI IMAGES
                # =========================
                prompt = f"{data.jewelry_type} made of {data.material} with {data.stone}, {data.description}"

                ai_images = generate_multiple_images(full_path, prompt)

                if ai_images:
                    # =========================
                    # ✅ SAVE ALL AI DESIGNS TO DB
                    # =========================
                   for img_path in ai_images:
                    design = AIDesign(
                        prompt=prompt,
                        image_path=img_path,
                        original_image=relative_path   # 🔥 ADD THIS
                    )
                    db.session.add(design)

                    db.session.commit()

                    print(f"✅ {len(ai_images)} AI IMAGES SAVED")

                else:
                    print("⚠️ AI generation failed")

            else:
                print("⚠️ No image uploaded")

            # =========================
            # 🔁 REDIRECT TO DESIGNER PAGE
            # =========================
            return redirect(url_for('designer'))

        except Exception as e:
            print("❌ ERROR:", e)
            return "Something went wrong!"

    return render_template('client.html')
# =========================
# DESIGNER DASHBOARD
# =========================
@app.route('/designer')
def designer():
    ai_designs = AIDesign.query.all()
    requests = ClientRequest.query.all()

    return render_template(
        'designer.html',
        ai_designs=ai_designs,
        requests=requests
    )


# =========================
# SELECT DESIGN
# =========================
@app.route('/select_design/<int:request_id>', methods=['GET', 'POST'])
def select_design(request_id):
    if request.method == 'POST':
        file = request.files['image']

        if file:
            filename = secure_filename(file.filename)

            relative_path = os.path.join("uploads", filename).replace("\\", "/")
            full_path = os.path.join("static", relative_path)

            file.save(full_path)

            design = Design(
                request_id=request_id,
                image_url=relative_path
            )
            db.session.add(design)

            req = ClientRequest.query.get(request_id)
            req.status = "Design Selected"

            # =========================
            # GET LATEST AI DESIGN
            # =========================
            ai_design = AIDesign.query.order_by(AIDesign.id.desc()).first()

            ai_image_path = None
            similarity = 0

            if ai_design:
                ai_image_path = ai_design.image_path

                similarity = compare_images(
                    full_path,
                    os.path.join("static", ai_image_path)
                )

            db.session.commit()

            print("UPLOADED IMAGE:", relative_path)
            print("AI IMAGE:", ai_image_path)

            return render_template(
                "result.html",
                similarity=similarity,
                uploaded_image=relative_path,
                ai_image=ai_image_path,
                design_id=design.id
            )

    return render_template('select_design.html', request_id=request_id)


# =========================
# COST
# =========================
@app.route('/cost/<int:design_id>', methods=['GET', 'POST'])
def cost(design_id):
    if request.method == 'POST':
        try:
            # =========================
            # 📥 GET FORM DATA
            # =========================
            weight = float(request.form.get('weight', 0))
            price = float(request.form.get('price', 0))
            stone = float(request.form.get('stone', 0))
            making_percent = float(request.form.get('making', 0))
            design_charges = float(request.form.get('design', 0))
            gst_percent = float(request.form.get('gst', 0))
            discount_percent = float(request.form.get('discount', 0))

            # =========================
            # 🧮 CALCULATIONS
            # =========================
            metal_cost = weight * price
            making_cost = metal_cost * (making_percent / 100)

            subtotal = metal_cost + making_cost + stone + design_charges
            tax = subtotal * (gst_percent / 100)
            discount_value = subtotal * (discount_percent / 100)

            total = subtotal + tax - discount_value

            # =========================
            # 💾 SAVE TO DATABASE
            # =========================
            cost = CostEstimation(
                design_id=design_id,
                gold_weight=weight,
                gold_price=price,
                stone_cost=stone,
                making_charges=making_cost,
                total_cost=total
            )

            db.session.add(cost)
            db.session.commit()

            print("✅ Cost Saved Successfully")

            # =========================
            # 🔁 REDIRECT (OPTIONAL)
            # =========================
            return redirect(url_for('designer'))

        except Exception as e:
            print("❌ ERROR:", e)
            return "Error in cost calculation"

    return render_template('cost.html', design_id=design_id)


# =========================
# MANAGER
# =========================
@app.route('/manager')
def manager():
    # 📋 Get all requests
    requests = ClientRequest.query.all()

    # 📊 Calculate counts (IMPORTANT: handle NULL also)
    pending_count = ClientRequest.query.filter(
        (ClientRequest.status == "Pending") | (ClientRequest.status == None)
    ).count()

    approved_count = ClientRequest.query.filter_by(status="Approved").count()
    rejected_count = ClientRequest.query.filter_by(status="Rejected").count()

    return render_template(
        'manager.html',
        requests=requests,
        pending_count=pending_count,
        approved_count=approved_count,
        rejected_count=rejected_count
    )

@app.route('/approve/<int:id>')
def approve(id):
    req = ClientRequest.query.get(id)
    req.status = "Approved"
    db.session.commit()
    return redirect('/manager')


@app.route('/reject/<int:id>')
def reject(id):
    req = ClientRequest.query.get(id)
    req.status = "Rejected"
    db.session.commit()
    return redirect('/manager')


# =========================
# ADMIN
# =========================
@app.route('/admin')
def admin():
    total = ClientRequest.query.count()
    approved = ClientRequest.query.filter_by(status="Approved").count()
    rejected = ClientRequest.query.filter_by(status="Rejected").count()
    pending = ClientRequest.query.filter_by(status="Pending").count()

    return render_template(
        'admin.html',
        total=total,
        approved=approved,
        rejected=rejected,
        pending=pending
    )


if __name__ == "__main__":
    app.run(debug=True)