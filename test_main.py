import csv
from datetime import date

import pytest
import requests

import main
from job_class import Job


# ---------- helpers ----------
def make_ad(**changes):
    """A raw ad like the one returned by the API. Change fields with keyword arguments."""
    ad = {
        'id': '31888613',
        'headline': 'Python developer',
        'webpage_url': 'https://example.com/ad/1',
        'salary_description': '30000 kr',
        'employer': {'name': 'Volvo'},
        'application_deadline': '2027-01-12T23:59:59',
        'workplace_address': {'city': 'Luleå'},
        'application_details': {'email': 'jobs@volvo.se', 'url': None},
    }
    ad.update(changes)
    return ad


def make_job(ad_id="1", title="Title"):
    return Job(title, "link", "Company", "Not specified", "2027-01-12", "Luleå", ad_id, "mail@x.se")


def fake_inputs(monkeypatch, answers):
    """Make input() return the given answers one after another."""
    answers = iter(answers)
    monkeypatch.setattr("builtins.input", lambda prompt="": next(answers))


# ---------- make_filename ----------
def test_make_filename_simple():
    assert main.make_filename("python", "lulea") == "python_lulea.csv"


def test_make_filename_removes_forbidden_characters():
    assert main.make_filename("C/C++ dev?", "lulea") == "cc_dev_lulea.csv"


def test_make_filename_replaces_spaces():
    assert main.make_filename("machine learning", "umea") == "machine_learning_umea.csv"


def test_make_filename_keeps_swedish_letters():
    assert main.make_filename("sjuksköterska", "pitea") == "sjuksköterska_pitea.csv"


def test_make_filename_is_not_too_long():
    assert len(main.make_filename("python " * 60, "lulea")) < 60


# ---------- create_job ----------
def test_create_job_full_ad():
    job = main.create_job(make_ad())
    assert job.title == "Python developer"
    assert job.company == "Volvo"
    assert job.city == "Luleå"
    assert job.salary == "30000 kr"
    assert job.deadline == "2027-01-12"
    assert job.ad_id == "31888613"
    assert job.apply_info == "jobs@volvo.se"


def test_create_job_missing_values_become_not_specified():
    ad = make_ad(salary_description=None, employer=None, application_deadline=None,
                 workplace_address=None, application_details=None)
    job = main.create_job(ad)
    assert job.salary == "Not specified"
    assert job.company == "Not specified"
    assert job.deadline == "Not specified"
    assert job.city == "Not specified"
    assert job.apply_info == "Not specified"


def test_create_job_empty_strings_become_not_specified():
    job = main.create_job(make_ad(salary_description="", employer={'name': ''}))
    assert job.salary == "Not specified"
    assert job.company == "Not specified"


def test_create_job_apply_info_uses_url_when_no_email():
    job = main.create_job(make_ad(application_details={'email': None, 'url': 'https://apply.me'}))
    assert job.apply_info == "https://apply.me"


# ---------- input helpers ----------
def test_get_required_input_asks_again_when_empty(monkeypatch, capsys):
    fake_inputs(monkeypatch, ["", "   ", "python"])
    assert main.get_required_input("job? ") == "python"
    assert "can not be empty" in capsys.readouterr().out


def test_get_number_valid(monkeypatch):
    fake_inputs(monkeypatch, ["5"])
    assert main.get_number("how many? ") == 5


def test_get_number_rejects_zero_text_and_too_big(monkeypatch):
    fake_inputs(monkeypatch, ["0", "abc", "101", "-3", "100"])
    assert main.get_number("how many? ") == 100


def test_get_apply_date_enter_means_today(monkeypatch):
    fake_inputs(monkeypatch, [""])
    assert main.get_apply_date() == date.today().isoformat()


def test_get_apply_date_custom_date(monkeypatch):
    fake_inputs(monkeypatch, ["2026-12-20"])
    assert main.get_apply_date() == "2026-12-20"


def test_get_apply_date_asks_again_on_invalid(monkeypatch):
    fake_inputs(monkeypatch, ["abc", "2026-13-45", "28/12/2026", "2026-1-5"])
    assert main.get_apply_date() == "2026-01-05"


# ---------- search_jobs (the network is faked) ----------
class FakeResponse:
    def __init__(self, data):
        self.data = data

    def json(self):
        return self.data


def test_search_jobs_returns_hits_and_sends_city_code(monkeypatch):
    sent = {}

    def fake_get(url, params, timeout):
        sent.update(params)
        return FakeResponse({'hits': [make_ad()]})

    monkeypatch.setattr(main.requests, "get", fake_get)
    jobs = main.search_jobs("python", "lulea", 5)
    assert len(jobs) == 1
    assert sent == {'q': 'python', 'municipality': '2580', 'limit': 5}


def test_search_jobs_no_connection_returns_none(monkeypatch, capsys):
    def fake_get(url, params, timeout):
        raise requests.exceptions.ConnectionError()

    monkeypatch.setattr(main.requests, "get", fake_get)
    assert main.search_jobs("python", "lulea", 5) is None
    assert "Could not connect" in capsys.readouterr().out


def test_search_jobs_api_error_without_hits_returns_none(monkeypatch):
    monkeypatch.setattr(main.requests, "get", lambda url, params, timeout: FakeResponse({'error': 'bad'}))
    assert main.search_jobs("python", "lulea", 5) is None


# ---------- show_jobs ----------
def test_show_jobs_none(capsys):
    main.show_jobs(None)
    assert "Search failed" in capsys.readouterr().out


def test_show_jobs_empty(capsys):
    main.show_jobs([])
    assert "NO jobs found" in capsys.readouterr().out


def test_show_jobs_prints_ads(capsys):
    main.show_jobs([make_ad(), make_ad(headline="Second ad")])
    out = capsys.readouterr().out
    assert "job1: Python developer" in out
    assert "job2: Second ad" in out
    assert "Company: Volvo" in out


# ---------- CSV files (each test works in its own temporary folder) ----------
def read_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as file:
        return list(csv.reader(file))


def test_save_jobs_writes_header_and_rows(tmp_path):
    file = tmp_path / "result.csv"
    main.save_jobs([make_job("1"), make_job("2")], str(file))
    rows = read_csv(file)
    assert rows[0][0] == "Title"
    assert len(rows) == 3
    assert rows[1][3] == "1"


def test_save_jobs_keeps_commas_inside_a_field(tmp_path):
    file = tmp_path / "result.csv"
    main.save_jobs([make_job("1", title="Senior dev, AI and BI")], str(file))
    rows = read_csv(file)
    assert rows[1][0] == "Senior dev, AI and BI"
    assert len(rows[1]) == 8


def test_save_applied_jobs_creates_file_with_header_and_date(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    added = main.save_applied_jobs([make_job("1"), make_job("2")], "2026-12-28")
    rows = read_csv("applied.csv")
    assert added == 2
    assert rows[0][-1] == "Applied date"
    assert rows[1][-1] == "2026-12-28"
    assert len(rows) == 3


def test_save_applied_jobs_skips_duplicates_and_keeps_old_date(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    main.save_applied_jobs([make_job("1")], "2026-12-20")
    added = main.save_applied_jobs([make_job("1"), make_job("2")], "2026-12-28")
    rows = read_csv("applied.csv")
    assert added == 1
    assert [row[3] for row in rows[1:]] == ["1", "2"]
    assert [row[-1] for row in rows[1:]] == ["2026-12-20", "2026-12-28"]


def test_save_applied_jobs_upgrades_old_file_without_date_column(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with open("applied.csv", "w", encoding="utf-8-sig", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["Title", "Company", "City", "Ad ID", "Link", "Apply info", "Deadline", "Salary"])
        writer.writerow(["Old", "Co", "Luleå", "111", "l", "a", "2027-01-01", "Not specified"])
    main.save_applied_jobs([make_job("2")], "2026-12-29")
    rows = read_csv("applied.csv")
    assert rows[0][-1] == "Applied date"
    assert rows[1][3] == "111"
    assert rows[2][-1] == "2026-12-29"


def test_get_saved_ids_without_file(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    assert main.get_saved_ids() == []


def test_get_saved_ids_ignores_empty_file_and_bad_rows(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    open("applied.csv", "w").close()
    assert main.get_saved_ids() == []
    with open("applied.csv", "w", encoding="utf-8-sig") as file:
        file.write("Title,Company,City,Ad ID\n\nx,y\nA,B,C,42\n")
    assert main.get_saved_ids() == ["42"]


def test_save_applied_jobs_fails_clearly_when_file_is_locked(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    main.save_applied_jobs([make_job("1")], "2026-12-28")

    def locked(*args, **kwargs):
        raise PermissionError("file is open in Excel")

    monkeypatch.setattr("builtins.open", locked)
    with pytest.raises(OSError):
        main.save_applied_jobs([make_job("2")], "2026-12-28")
