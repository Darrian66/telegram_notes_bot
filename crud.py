from sqlalchemy import Select, delete
from database import SessionLocal
from models import Note


async def get_user_notes(user_id: int):
    with SessionLocal() as session:
        query = Select(Note).where(Note.user_id == user_id)
        result = session.execute(query)
        notes_list = result.scalars().all()
        return notes_list
async def edit_note(note_id: int, new_text: str):
    with SessionLocal() as session:
        current_note = session.get(Note, note_id)

        if current_note:
            current_note.note = new_text
            session.commit()
            return True
        return False
async def delete_note(note_id: int):
    with SessionLocal() as session:
        note = session.get(Note, note_id)
        if note:
            session.delete(note)
            session.commit()
            return True
        return False
async def delete_all_notes(user_id:int):
    with SessionLocal() as session:
        query = delete(Note).where(Note.user_id == user_id)
        session.execute(query)
        session.commit()
async def add_note(note_for_add: str, user_id: int):
    with SessionLocal() as session:
        new_note = Note(note=note_for_add, user_id=user_id)
        session.add(new_note)
        session.commit()
        return new_note
        