# Try `specfactory init`

Use a throwaway folder. This runs the branch's own build, so nothing is installed globally apart from what `init` lists in its plan.

```powershell
mkdir C:\temp\sf-try; cd C:\temp\sf-try
git init
"hello" | Out-File README.md
uvx --refresh --from "C:\Development\Personel\Apps\Spec Factory" specfactory init
```

| Step | Expect |
| --- | --- |
| Choose 1 (Claude) or 2 (Copilot) | One short plan listing each change |
| Answer `n` | "Declined" and no new files (`git status`) |
| Run it again and answer `y` | Spec Kit and Spec Factory are set up; verdict "ready with limitations" |
| Run it again | "already installed", with no question |
| In another new Git folder, create an empty `.specify` folder and run it | It stops, names `.specify`, and changes nothing |

The long `uvx --from` command is temporary. US-003 replaces it with `uv tool install specfactory`.
