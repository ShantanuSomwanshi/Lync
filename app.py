from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import os

app = Flask(__name__, static_folder='.', static_url_path='')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(os.path.dirname(__file__), 'lync.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

CORS(app)
db = SQLAlchemy(app)


# ── Models ────────────────────────────────────────────────────────────────────

class User(db.Model):
    __tablename__ = 'users'

    id            = db.Column(db.Integer, primary_key=True)
    name          = db.Column(db.String(120), nullable=False)
    email         = db.Column(db.String(200), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    bio           = db.Column(db.Text, default='')
    experience    = db.Column(db.String(50), default='')
    stack         = db.Column(db.String(300), default='')
    hackathons    = db.Column(db.Text, default='')
    picture       = db.Column(db.Text, default='')
    created_at    = db.Column(db.DateTime, default=datetime.utcnow)

    posts = db.relationship('Post', backref='author', lazy=True)

    def to_dict(self):
        return {
            'id':         self.id,
            'name':       self.name,
            'email':      self.email,
            'bio':        self.bio,
            'experience': self.experience,
            'stack':      self.stack,
            'hackathons': self.hackathons,
            'picture':    self.picture,
        }


class Post(db.Model):
    __tablename__ = 'posts'

    id           = db.Column(db.Integer, primary_key=True)
    user_id      = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    title        = db.Column(db.String(200), nullable=False)
    description  = db.Column(db.Text, nullable=False)
    roles_needed = db.Column(db.String(300), default='')
    tech_stack   = db.Column(db.String(300), default='')
    hackathon    = db.Column(db.String(200), default='')
    team_name    = db.Column(db.String(200), default='')
    created_at   = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id':           self.id,
            'title':        self.title,
            'description':  self.description,
            'roles_needed': self.roles_needed,
            'tech_stack':   self.tech_stack,
            'hackathon':    self.hackathon,
            'team_name':    self.team_name,
            'created_at':   self.created_at.isoformat(),
            'author_name':  self.author.name if self.author else '',
            'author_id':    self.user_id,
        }


class JoinRequest(db.Model):
    __tablename__ = 'join_requests'

    id           = db.Column(db.Integer, primary_key=True)
    post_id      = db.Column(db.Integer, db.ForeignKey('posts.id'), nullable=False)
    requester_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    status       = db.Column(db.String(50), default='pending')
    created_at   = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id':           self.id,
            'post_id':      self.post_id,
            'requester_id': self.requester_id,
            'status':       self.status,
        }


class Message(db.Model):
    __tablename__ = 'messages'

    id          = db.Column(db.Integer, primary_key=True)
    post_id     = db.Column(db.Integer, db.ForeignKey('posts.id'), nullable=False)
    sender_id   = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    receiver_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    body        = db.Column(db.Text, nullable=False)
    created_at  = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self, sender_name=''):
        return {
            'id':          self.id,
            'sender_id':   self.sender_id,
            'sender_name': sender_name,
            'body':        self.body,
            'created_at':  self.created_at.isoformat(),
        }


class Team(db.Model):
    __tablename__ = 'teams'

    id         = db.Column(db.Integer, primary_key=True)
    post_id    = db.Column(db.Integer, db.ForeignKey('posts.id'), nullable=False, unique=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id':         self.id,
            'post_id':    self.post_id,
            'created_at': self.created_at.isoformat(),
        }


class TeamMessage(db.Model):
    __tablename__ = 'team_messages'

    id         = db.Column(db.Integer, primary_key=True)
    post_id    = db.Column(db.Integer, db.ForeignKey('posts.id'), nullable=False)
    sender_id  = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    body       = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self, sender_name=''):
        return {
            'id':          self.id,
            'sender_id':   self.sender_id,
            'sender_name': sender_name,
            'body':        self.body,
            'created_at':  self.created_at.isoformat(),
        }


# ── Routes ────────────────────────────────────────────────────────────────────

@app.route('/')
def home():
    return app.send_static_file('auth.html')

@app.route('/<path:path>')
def static_proxy(path):
    static_path = os.path.join(os.path.dirname(__file__), path)
    if os.path.isfile(static_path):
        return send_from_directory(os.path.dirname(__file__), path)
    return jsonify({'success': False, 'error': 'Not found'}), 404


@app.route('/signup', methods=['POST'])
def signup():
    data = request.get_json()
    name     = (data.get('name') or '').strip()
    email    = (data.get('email') or '').strip()
    password = (data.get('password') or '').strip()

    if not name or not email or not password:
        return jsonify({'success': False, 'error': 'All fields are required'}), 400

    if User.query.filter_by(email=email).first():
        return jsonify({'success': False, 'error': 'Email already registered'}), 409

    user = User(
        name=name,
        email=email,
        password_hash=generate_password_hash(password),
    )
    db.session.add(user)
    db.session.commit()

    return jsonify({'success': True, 'user': {'id': user.id, 'name': user.name, 'email': user.email}})


@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    email    = (data.get('email') or '').strip()
    password = (data.get('password') or '').strip()

    user = User.query.filter_by(email=email).first()
    if not user or not check_password_hash(user.password_hash, password):
        return jsonify({'success': False, 'error': 'Invalid credentials'}), 401

    return jsonify({'success': True, 'user': {'id': user.id, 'name': user.name, 'email': user.email}})


@app.route('/api/feed', methods=['GET'])
def feed():
    tech_stack_filter = request.args.get('tech_stack', '').strip()
    role_filter       = request.args.get('role', '').strip()

    query = Post.query.order_by(Post.created_at.desc())

    if tech_stack_filter:
        query = query.filter(Post.tech_stack.ilike(f'%{tech_stack_filter}%'))
    if role_filter:
        query = query.filter(Post.roles_needed.ilike(f'%{role_filter}%'))

    posts = query.all()
    return jsonify({'success': True, 'posts': [p.to_dict() for p in posts]})


@app.route('/api/posts', methods=['POST'])
def create_post():
    data = request.get_json()
    title       = (data.get('title') or '').strip()
    description = (data.get('description') or '').strip()
    team_name   = (data.get('team_name') or '').strip()
    user_id     = data.get('user_id')

    if not title or not description:
        return jsonify({'success': False, 'error': 'Title and description required'}), 400

    try:
        user_id = int(user_id)
    except (TypeError, ValueError):
        return jsonify({'success': False, 'error': 'Valid user_id is required'}), 400

    if not db.session.get(User, user_id):
        return jsonify({'success': False, 'error': 'Valid user_id is required'}), 400

    post = Post(
        user_id      = user_id,
        title        = title,
        description  = description,
        roles_needed = (data.get('roles_needed') or '').strip(),
        tech_stack   = (data.get('tech_stack') or '').strip(),
        hackathon    = (data.get('hackathon') or '').strip(),
        team_name    = team_name,
    )
    db.session.add(post)
    db.session.commit()

    return jsonify({'success': True, 'post': post.to_dict()})


@app.route('/api/requests/mine', methods=['GET'])
def my_requests():
    user_id = request.args.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'error': 'user_id is required'}), 400

    try:
        user_id_int = int(user_id)
    except ValueError:
        return jsonify({'success': False, 'error': 'Invalid user_id'}), 400

    requests_query = db.session.query(JoinRequest, Post, User).join(
        Post, JoinRequest.post_id == Post.id
    ).join(
        User, Post.user_id == User.id
    ).filter(JoinRequest.requester_id == user_id_int).order_by(JoinRequest.created_at.desc())

    result = []
    for join_request, post, poster in requests_query.all():
        result.append({
            'id': join_request.id,
            'post_id': post.id,
            'post_title': post.title,
            'hackathon': post.hackathon,
            'poster_name': poster.name,
            'poster_id': poster.id,
            'status': join_request.status,
            'created_at': join_request.created_at.isoformat(),
        })

    return jsonify({'success': True, 'requests': result})


@app.route('/api/requests', methods=['POST'])
def create_request():
    data = request.get_json()
    post_id = data.get('post_id')
    requester_id = data.get('requester_id')

    if not post_id or not requester_id:
        return jsonify({'success': False, 'error': 'post_id and requester_id are required'}), 400

    try:
        post_id = int(post_id)
        requester_id = int(requester_id)
    except (TypeError, ValueError):
        return jsonify({'success': False, 'error': 'Invalid post or user IDs'}), 400

    if not db.session.get(Post, post_id) or not db.session.get(User, requester_id):
        return jsonify({'success': False, 'error': 'Invalid post or user'}), 400

    existing = JoinRequest.query.filter_by(
        post_id=post_id,
        requester_id=requester_id,
        status='pending'
    ).first()
    if existing:
        return jsonify({'success': False, 'error': 'Request already pending'}), 409

    join_request = JoinRequest(post_id=post_id, requester_id=requester_id)
    db.session.add(join_request)
    db.session.commit()

    return jsonify({'success': True, 'request': join_request.to_dict()})


@app.route('/api/requests/received', methods=['GET'])
def received_requests():
    user_id = request.args.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'error': 'user_id is required'}), 400

    try:
        user_id_int = int(user_id)
    except ValueError:
        return jsonify({'success': False, 'error': 'Invalid user_id'}), 400

    requests_query = db.session.query(JoinRequest, Post, User).join(
        Post, JoinRequest.post_id == Post.id
    ).join(
        User, JoinRequest.requester_id == User.id
    ).filter(Post.user_id == user_id_int).order_by(JoinRequest.created_at.desc())

    result = []
    for join_request, post, requester in requests_query.all():
        result.append({
            'id': join_request.id,
            'post_id': post.id,
            'post_title': post.title,
            'hackathon': post.hackathon,
            'requester_name': requester.name,
            'requester_id': requester.id,
            'status': join_request.status,
            'created_at': join_request.created_at.isoformat(),
        })

    return jsonify({'success': True, 'requests': result})


@app.route('/api/requests/<int:request_id>/accept', methods=['POST'])
def accept_request(request_id):
    join_request = db.session.get(JoinRequest, request_id)
    if not join_request:
        return jsonify({'success': False, 'error': 'Request not found'}), 404

    join_request.status = 'accepted'
    db.session.commit()

    # Create Team if it doesn't exist
    post = db.session.get(Post, join_request.post_id)
    team = Team.query.filter_by(post_id=join_request.post_id).first()
    if not team:
        team = Team(post_id=join_request.post_id)
        db.session.add(team)
        db.session.commit()

    return jsonify({'success': True, 'request': join_request.to_dict()})


@app.route('/api/requests/<int:request_id>/reject', methods=['POST'])
def reject_request(request_id):
    join_request = db.session.get(JoinRequest, request_id)
    if not join_request:
        return jsonify({'success': False, 'error': 'Request not found'}), 404

    join_request.status = 'rejected'
    db.session.commit()

    return jsonify({'success': True, 'request': join_request.to_dict()})
def get_chat():
    post_id = request.args.get('post_id')
    user_a = request.args.get('user_a')
    user_b = request.args.get('user_b')

    if not post_id or not user_a or not user_b:
        return jsonify({'success': False, 'error': 'post_id, user_a, and user_b are required'}), 400

    try:
        post_id_int = int(post_id)
        user_a_int = int(user_a)
        user_b_int = int(user_b)
    except ValueError:
        return jsonify({'success': False, 'error': 'Invalid identifiers'}), 400

    messages_query = db.session.query(Message, User).join(
        User, Message.sender_id == User.id
    ).filter(
        Message.post_id == post_id_int,
        ((Message.sender_id == user_a_int) & (Message.receiver_id == user_b_int)) |
        ((Message.sender_id == user_b_int) & (Message.receiver_id == user_a_int))
    ).order_by(Message.created_at.asc())

    messages = [msg.to_dict(sender_name=sender.name) for msg, sender in messages_query.all()]
    return jsonify({'success': True, 'messages': messages})


@app.route('/api/chat', methods=['POST'])
def send_chat():
    data = request.get_json()
    post_id = data.get('post_id')
    sender_id = data.get('sender_id')
    receiver_id = data.get('receiver_id')
    body = (data.get('body') or '').strip()

    if not post_id or not sender_id or not receiver_id or not body:
        return jsonify({'success': False, 'error': 'post_id, sender_id, receiver_id, and body are required'}), 400

    try:
        post_id = int(post_id)
        sender_id = int(sender_id)
        receiver_id = int(receiver_id)
    except (TypeError, ValueError):
        return jsonify({'success': False, 'error': 'Invalid post or user IDs'}), 400

    if not db.session.get(Post, post_id) or not db.session.get(User, sender_id) or not db.session.get(User, receiver_id):
        return jsonify({'success': False, 'error': 'Invalid post or user IDs'}), 400

    message = Message(
        post_id=post_id,
        sender_id=sender_id,
        receiver_id=receiver_id,
        body=body,
    )
    db.session.add(message)
    db.session.commit()

    sender = db.session.get(User, sender_id)
    return jsonify({'success': True, 'message': message.to_dict(sender_name=sender.name if sender else '')})


@app.route('/api/teams', methods=['GET'])
def get_teams():
    user_id = request.args.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'error': 'user_id is required'}), 400

    try:
        user_id_int = int(user_id)
    except ValueError:
        return jsonify({'success': False, 'error': 'Invalid user_id'}), 400

    teams_query = db.session.query(Team, Post, User).join(
        Post, Team.post_id == Post.id
    ).join(
        User, Post.user_id == User.id
    ).filter(
        (Post.user_id == user_id_int) |
        (Post.id.in_(
            db.session.query(Post.id).join(
                JoinRequest, Post.id == JoinRequest.post_id
            ).filter(JoinRequest.requester_id == user_id_int, JoinRequest.status == 'accepted')
        ))
    ).order_by(Team.created_at.desc())

    result = []
    for team, post, poster in teams_query.all():
        accepted_members = db.session.query(JoinRequest, User).join(
            User, JoinRequest.requester_id == User.id
        ).filter(JoinRequest.post_id == post.id, JoinRequest.status == 'accepted').all()

        member_list = [{'id': poster.id, 'name': poster.name, 'is_lead': True}]
        for join_req, member in accepted_members:
            member_list.append({'id': member.id, 'name': member.name, 'is_lead': False})

        result.append({
            'id':       team.id,
            'post_id':  post.id,
            'title':    post.title,
            'team_name': post.team_name,
            'lead':     {'id': poster.id, 'name': poster.name},
            'members':  member_list,
        })

    return jsonify({'success': True, 'teams': result})


@app.route('/api/team-chat', methods=['GET'])
def get_team_chat():
    post_id = request.args.get('post_id')
    if not post_id:
        return jsonify({'success': False, 'error': 'post_id is required'}), 400

    try:
        post_id_int = int(post_id)
    except ValueError:
        return jsonify({'success': False, 'error': 'Invalid post_id'}), 400

    if not db.session.get(Post, post_id_int):
        return jsonify({'success': False, 'error': 'Post not found'}), 404

    messages_query = db.session.query(TeamMessage, User).join(
        User, TeamMessage.sender_id == User.id
    ).filter(TeamMessage.post_id == post_id_int).order_by(TeamMessage.created_at.asc())

    messages = [msg.to_dict(sender_name=sender.name) for msg, sender in messages_query.all()]
    return jsonify({'success': True, 'messages': messages})


@app.route('/api/team-chat', methods=['POST'])
def send_team_chat():
    data = request.get_json()
    post_id = data.get('post_id')
    sender_id = data.get('sender_id')
    body = (data.get('body') or '').strip()

    if not post_id or not sender_id or not body:
        return jsonify({'success': False, 'error': 'post_id, sender_id, and body are required'}), 400

    try:
        post_id = int(post_id)
        sender_id = int(sender_id)
    except (TypeError, ValueError):
        return jsonify({'success': False, 'error': 'Invalid post or user IDs'}), 400

    if not db.session.get(Post, post_id) or not db.session.get(User, sender_id):
        return jsonify({'success': False, 'error': 'Invalid post or user IDs'}), 400

    message = TeamMessage(
        post_id=post_id,
        sender_id=sender_id,
        body=body,
    )
    db.session.add(message)
    db.session.commit()

    sender = db.session.get(User, sender_id)
    return jsonify({'success': True, 'message': message.to_dict(sender_name=sender.name if sender else '')})


@app.route('/api/profile/<int:user_id>', methods=['GET'])
def get_profile(user_id):
    user = db.session.get(User, user_id)
    if not user:
        return jsonify({'success': False, 'error': 'User not found'}), 404
    return jsonify({'success': True, 'user': user.to_dict()})


@app.route('/api/profile/update', methods=['POST'])
def update_profile():
    data = request.get_json()
    user = db.session.get(User, data.get('user_id'))
    if not user:
        return jsonify({'success': False, 'error': 'User not found'}), 404

    user.name       = (data.get('name') or user.name).strip()
    user.bio        = (data.get('bio') or '').strip()
    user.experience = (data.get('experience') or '').strip()
    user.stack      = (data.get('stack') or '').strip()
    user.hackathons = (data.get('hackathons') or '').strip()
    picture = (data.get('picture') or '').strip()
    if picture:
        user.picture = picture
    db.session.commit()

    return jsonify({'success': True, 'user': user.to_dict()})


# ── Startup ───────────────────────────────────────────────────────────────────

with app.app_context():
    db.create_all()

if __name__ == '__main__':
    app.run(debug=True, port=5000)
