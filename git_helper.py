import subprocess
import os

def run_git_command(args, repo_path):
    """Git command run karke clean text output laata hai."""
    result = subprocess.run(
        ["git"] + args,
        cwd=repo_path,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="ignore"
    )
    return result.stdout.rstrip()

def get_repo_changes(repo_path):
    """Repo ke modified aur untracked (naye) files ka status aur diff nikalta hai."""
    status_output = run_git_command(["status", "--short"], repo_path)
    
    if not status_output:
        return {
            "has_changes": False,
            "files": [],
            "diff": ""
        }

    # Modified files ka diff
    diff_text = run_git_command(["diff"], repo_path)
    
    files = []
    untracked_diffs = []

    for line in status_output.splitlines():
        code = line[:2].strip()
        filename = line[3:].strip()
        files.append({"status": code, "name": filename})

        # Agar file nayi (untracked '??') hai, toh uska content manually read karo
        if code == "??":
            file_path = os.path.join(repo_path, filename)
            if os.path.isfile(file_path):
                try:
                    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                        content = f.read()
                    untracked_diffs.append(f"\n--- NEW FILE: {filename} ---\n{content}")
                except Exception as e:
                    untracked_diffs.append(f"\n--- NEW FILE: {filename} (Could not read: {e}) ---")

    full_diff = diff_text + "\n" + "\n".join(untracked_diffs)

    return {
        "has_changes": True,
        "files": files,
        "diff": full_diff.strip()
    }




def commit_and_push(repo_path, commit_message):
    """Approved changes ko stage, commit aur GitHub par push karta hai."""
    # 1. Stage all changes
    add_res = subprocess.run(
        ["git", "add", "."],
        cwd=repo_path,
        capture_output=True,
        text=True
    )
    if add_res.returncode != 0:
        return False, f"git add failed: {add_res.stderr}"

    # 2. Commit
    commit_res = subprocess.run(
        ["git", "commit", "-m", commit_message],
        cwd=repo_path,
        capture_output=True,
        text=True
    )
    if commit_res.returncode != 0:
        return False, f"git commit failed: {commit_res.stderr or commit_res.stdout}"

    # 3. Push
    push_res = subprocess.run(
        ["git", "push"],
        cwd=repo_path,
        capture_output=True,
        text=True
    )
    if push_res.returncode != 0:
        return False, f"git push failed: {push_res.stderr}"

    return True, push_res.stdout or "Successfully pushed to GitHub!"

# Test karne ke liye
if __name__ == "__main__":
    # Apne demo repo ka path yahan daalo
    test_repo = r"C:\Users\LENOVO\OneDrive\Desktop\Agentathon26_Dec\agentathon-demo-repo"
    changes = get_repo_changes(test_repo)
    print("Has changes:", changes["has_changes"])
    print("Files:", changes["files"])
    print("Diff:\n", changes["diff"])


