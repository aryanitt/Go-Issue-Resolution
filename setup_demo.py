import os
import subprocess
import shutil

def setup():
    demo_dir = os.path.abspath("./demo_repos")
    gin_dir = os.path.join(demo_dir, "gin")
    
    print(f"Setting up demo environments in: {demo_dir}")
    if not os.path.exists(demo_dir):
        os.makedirs(demo_dir)
        
    if os.path.exists(gin_dir):
        print(f"Directory {gin_dir} already exists. Skipping clone.")
    else:
        print("Cloning a shallow copy of gin-gonic/gin for repository exploration tests...")
        try:
            subprocess.run(
                ["git", "clone", "--depth", "1", "https://github.com/gin-gonic/gin.git", gin_dir],
                check=True
            )
            print("Successfully cloned gin-gonic/gin.")
        except Exception as e:
            print(f"Warning: Failed to clone Gin via Git ({str(e)}). Creating simulated source files...")
            os.makedirs(gin_dir, exist_ok=True)
            with open(os.path.join(gin_dir, "recovery.go"), "w") as f:
                f.write("package gin\n\nfunc Recovery() {}\n")
            with open(os.path.join(gin_dir, "go.mod"), "w") as f:
                f.write("module github.com/gin-gonic/gin\ngo 1.20\n")

    cobra_dir = os.path.join(demo_dir, "cobra")
    if os.path.exists(cobra_dir):
        print(f"Directory {cobra_dir} already exists. Skipping clone.")
    else:
        print("Cloning a shallow copy of spf13/cobra for repository exploration tests...")
        try:
            subprocess.run(
                ["git", "clone", "--depth", "1", "https://github.com/spf13/cobra.git", cobra_dir],
                check=True
            )
            print("Successfully cloned spf13/cobra.")
        except Exception as e:
            print(f"Warning: Failed to clone Cobra via Git ({str(e)}). Creating simulated source files...")
            os.makedirs(cobra_dir, exist_ok=True)
            with open(os.path.join(cobra_dir, "command.go"), "w") as f:
                f.write("package cobra\n\ntype Command struct {}\n")
            with open(os.path.join(cobra_dir, "go.mod"), "w") as f:
                f.write("module github.com/spf13/cobra\ngo 1.20\n")


if __name__ == "__main__":
    setup()
