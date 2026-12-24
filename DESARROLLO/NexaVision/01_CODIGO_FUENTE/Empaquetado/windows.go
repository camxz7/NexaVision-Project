package main
import("fmt";"os";"os/exec";"path/filepath")
func main(){
 exe,err:=os.Executable(); if err!=nil {fail(err);return}
 root:=filepath.Clean(filepath.Join(filepath.Dir(exe),"..","..","01_CODIGO_FUENTE","Desktop"))
 script:=filepath.Join(root,"puente.py"); if _,err=os.Stat(script);err!=nil {fail(err);return}
 var cmd *exec.Cmd
 if p,e:=exec.LookPath("py.exe");e==nil {cmd=exec.Command(p,"-3",script)} else if p,e:=exec.LookPath("python.exe");e==nil {cmd=exec.Command(p,script)} else {fail(fmt.Errorf("Instale Python 3 y agreguelo al PATH"));return}
 cmd.Dir=root;cmd.Stdout=os.Stdout;cmd.Stderr=os.Stderr;cmd.Stdin=os.Stdin
 if err=cmd.Run();err!=nil {fail(err)}
}
func fail(err error){fmt.Fprintln(os.Stderr,"NexaVision:",err);fmt.Println("Pulse Enter para cerrar");fmt.Scanln();os.Exit(1)}
